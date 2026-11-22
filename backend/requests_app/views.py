from django.http import HttpResponse
from django.core.files.base import ContentFile
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
import base64
import binascii
from io import BytesIO
from PIL import Image, ImageChops
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from .models import Notification, ReplacementRequest, StatusHistory
from .documents import build_school_id_endorsement_letter
from .permissions import IsDepartmentHead, IsOsas, IsPublicUser, IsStudio
from .serializers import (NotificationSerializer, ReplacementRequestSerializer,
                          StudioFormSerializer)
from .services import change_status


def requests_visible_to(user):
    queryset = ReplacementRequest.objects.select_related('student').prefetch_related('history')
    if user.role == 'public':
        return queryset.filter(student=user)
    if user.role == 'department_head':
        return queryset.filter(student__department=user.department)
    if user.role == 'osas':
        return queryset.filter(department_endorsed=True).exclude(
            status=ReplacementRequest.Status.DEPARTMENT_SIGNED,
        )
    if user.role == 'studio':
        return queryset.filter(status__in=(
            ReplacementRequest.Status.APPROVED,
            ReplacementRequest.Status.FOR_STUDIO,
            ReplacementRequest.Status.READY,
            ReplacementRequest.Status.COMPLETED,
        ))
    return queryset.none()


class RequestListCreateView(generics.ListCreateAPIView):
    serializer_class = ReplacementRequestSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return requests_visible_to(self.request.user)

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsPublicUser()]
        return [permissions.IsAuthenticated()]


class RequestDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = ReplacementRequestSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return requests_visible_to(self.request.user)

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH'):
            return [IsPublicUser()]
        return [permissions.IsAuthenticated()]


@api_view(['POST'])
@permission_classes([IsDepartmentHead])
def department_endorse(request, pk):
    item = get_object_or_404(requests_visible_to(request.user), pk=pk)
    if not request.user.department or request.user.department != item.student.department:
        return Response({'detail': 'This request is outside your department.'}, status=403)
    if item.status != ReplacementRequest.Status.DEPARTMENT_REVIEW:
        return Response({'detail': 'This request is not awaiting Department Head review.'}, status=400)
    action = request.data.get('action')
    remarks = request.data.get('remarks', '')
    if action not in ('approve', 'needs_correction'):
        return Response({'detail': 'Choose approve or needs_correction.'}, status=400)
    if action == 'needs_correction' and not remarks.strip():
        return Response({'detail': 'Add a note explaining what the student should correct.'}, status=400)
    signature_file = None
    if action == 'approve':
        data_url = request.data.get('signature_data', '')
        prefix = 'data:image/png;base64,'
        if not isinstance(data_url, str) or not data_url.startswith(prefix):
            return Response({'detail': 'Draw your signature before approving the letter.'}, status=400)
        try:
            raw_signature = base64.b64decode(data_url[len(prefix):], validate=True)
            if not raw_signature or len(raw_signature) > 1024 * 1024:
                raise ValueError('Invalid signature size.')
            signature_image = Image.open(BytesIO(raw_signature))
            if signature_image.format != 'PNG' or signature_image.width > 1200 or signature_image.height > 500:
                raise ValueError('Invalid signature image.')
            signature_image = signature_image.convert('RGB')
            if ImageChops.difference(signature_image, Image.new('RGB', signature_image.size, 'white')).getbbox() is None:
                raise ValueError('Signature cannot be blank.')
        except (binascii.Error, ValueError, OSError) as error:
            return Response({'detail': str(error) or 'Invalid signature image.'}, status=400)
        signature_file = ContentFile(raw_signature, name=f'request-{item.pk}-department-head-signature.png')
    item.department_endorsed = action == 'approve'
    item.department_remarks = remarks
    if action == 'approve':
        item.department_signed_by = request.user
        item.department_signed_at = timezone.now()
        item.department_signature.save(signature_file.name, signature_file, save=False)
    else:
        item.department_signed_by = None
        item.department_signed_at = None
        item.department_signature = None
    item.save(update_fields=['department_endorsed', 'department_remarks', 'department_signed_by',
                             'department_signed_at', 'department_signature', 'updated_at'])
    next_status = (ReplacementRequest.Status.DEPARTMENT_SIGNED if action == 'approve'
                   else ReplacementRequest.Status.NEEDS_CORRECTION)
    item = change_status(item, request.user, next_status, remarks)
    return Response(ReplacementRequestSerializer(item, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([IsOsas])
def osas_review(request, pk):
    item = get_object_or_404(requests_visible_to(request.user), pk=pk)
    action = request.data.get('action')
    remarks = request.data.get('remarks', '')
    if action == 'release_form':
        if item.status != ReplacementRequest.Status.OSAS_FORM_REQUESTED:
            return Response({'detail': 'The student has not requested the OSAS form.'}, status=400)
        item = change_status(item, request.user, ReplacementRequest.Status.STUDENT_FORM,
                             'OSAS released the School ID Endorsement Form to the student.')
        Notification.objects.create(recipient=item.student, request=item,
                                    message='OSAS released the School ID Endorsement Form. Complete it and submit it back to OSAS.')
        return Response(ReplacementRequestSerializer(item, context={'request': request}).data)
    actions = {
        'approve': ReplacementRequest.Status.APPROVED,
        'needs_correction': ReplacementRequest.Status.NEEDS_CORRECTION,
        'reject': ReplacementRequest.Status.REJECTED,
    }
    if action not in actions:
        return Response({'detail': 'Action must be approve, needs_correction, or reject.'}, status=400)
    if action == 'approve' and not item.department_endorsed:
        return Response({'detail': 'Department Head endorsement is required before approval.'}, status=400)
    if action == 'approve' and not item.studio_form_submitted:
        return Response({'detail': 'The student must complete and submit the School ID Endorsement Letter first.'}, status=400)
    if item.status != ReplacementRequest.Status.UNDER_REVIEW:
        return Response({'detail': 'This request is not awaiting OSAS review.'}, status=400)
    if action in ('needs_correction', 'reject') and not remarks:
        return Response({'detail': 'Please include remarks for this decision.'}, status=400)
    item = change_status(item, request.user, actions[action], remarks)
    return Response(ReplacementRequestSerializer(item, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([IsPublicUser])
@transaction.atomic
def submit_signed_letter_to_osas(request, pk):
    item = get_object_or_404(ReplacementRequest, pk=pk, student=request.user)
    if item.status != ReplacementRequest.Status.DEPARTMENT_SIGNED or not item.department_endorsed:
        return Response({'detail': 'The Department Head must sign the explanation letter first.'}, status=400)
    item = change_status(item, request.user, ReplacementRequest.Status.OSAS_FORM_REQUESTED,
                         'Student sent the signed explanation letter to OSAS and requested the form.')
    from accounts.models import User
    for osas_user in User.objects.filter(role=User.Role.OSAS, is_active=True):
        Notification.objects.create(recipient=osas_user, request=item,
                                    message=f'{item.student.get_full_name() or item.student.username} sent a signed explanation letter and requested the OSAS form.')
    return Response(ReplacementRequestSerializer(item, context={'request': request}).data)


@api_view(['POST'])
@permission_classes([IsPublicUser])
@transaction.atomic
def submit_studio_form(request, pk):
    item = get_object_or_404(ReplacementRequest, pk=pk, student=request.user)
    if not item.department_endorsed:
        return Response({'detail': 'The Department Head must approve the request first.'}, status=400)
    if item.status not in (ReplacementRequest.Status.STUDENT_FORM,
                           ReplacementRequest.Status.NEEDS_CORRECTION):
        return Response({'detail': 'OSAS must release the form before the student can submit it.'}, status=400)
    old_status = item.status
    serializer = StudioFormSerializer(item, data=request.data)
    serializer.is_valid(raise_exception=True)
    item = serializer.save()
    _record_studio_form_submission(item, request.user, old_status)
    return Response(ReplacementRequestSerializer(item, context={'request': request}).data)


def _record_studio_form_submission(item, actor, previous_status):
    student_message = 'Your School ID Endorsement Letter was submitted to OSAS for review.'
    history_remarks = 'Student submitted the School ID Endorsement Letter to OSAS.'
    StatusHistory.objects.get_or_create(
        request=item, changed_by=actor, from_status=previous_status,
        to_status=item.status, remarks=history_remarks,
    )
    Notification.objects.get_or_create(
        recipient=item.student, request=item, message=student_message,
    )
    from accounts.models import User
    osas_message = f'Studio form submitted for {item.student.get_full_name() or item.student.username}.'
    for osas_user in User.objects.filter(role=User.Role.OSAS, is_active=True):
        Notification.objects.get_or_create(
            recipient=osas_user, request=item, message=osas_message,
        )


@api_view(['POST'])
@permission_classes([IsStudio])
def studio_update(request, pk):
    item = get_object_or_404(requests_visible_to(request.user), pk=pk)
    next_status = request.data.get('status')
    allowed = {
        ReplacementRequest.Status.APPROVED: ReplacementRequest.Status.FOR_STUDIO,
        ReplacementRequest.Status.FOR_STUDIO: ReplacementRequest.Status.READY,
        ReplacementRequest.Status.READY: ReplacementRequest.Status.COMPLETED,
    }
    if next_status not in (ReplacementRequest.Status.FOR_STUDIO, ReplacementRequest.Status.READY,
                           ReplacementRequest.Status.COMPLETED):
        return Response({'detail': 'Studio can set For Studio Processing, Ready for Pickup, or Completed.'}, status=400)
    if allowed.get(item.status) != next_status:
        return Response({'detail': 'This status transition is not allowed.'}, status=400)
    return Response(ReplacementRequestSerializer(
        change_status(item, request.user, next_status, request.data.get('remarks', '')),
        context={'request': request},
    ).data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_form(request, pk):
    item = get_object_or_404(requests_visible_to(request.user), pk=pk)
    if not item.control_number:
        return Response({'detail': 'The form is available after OSAS approval.'}, status=400)
    if not item.studio_form_submitted:
        return Response({'detail': 'The student must submit the School ID Endorsement Letter first.'}, status=400)
    response = HttpResponse(build_school_id_endorsement_letter(item), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{item.control_number}-school-id-endorsement-letter.pdf"'
    return response


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_signed_letter(request, pk):
    item = get_object_or_404(requests_visible_to(request.user), pk=pk)
    if not item.department_endorsed or not item.department_signed_at:
        return Response({'detail': 'The Department Head has not signed this letter yet.'}, status=400)
    from .documents import build_signed_explanation_letter
    response = HttpResponse(build_signed_explanation_letter(item), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="request-{item.pk}-signed-explanation-letter.pdf"'
    return response


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_department_signature(request, pk):
    item = get_object_or_404(requests_visible_to(request.user), pk=pk)
    if not item.department_endorsed or not item.department_signature:
        return Response({'detail': 'The Department Head has not signed this letter yet.'}, status=404)
    with item.department_signature.open('rb') as signature:
        response = HttpResponse(signature.read(), content_type='image/png')
    response['Cache-Control'] = 'private, no-store'
    response['Content-Disposition'] = 'inline; filename="department-head-signature.png"'
    return response


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_notification_read(request, pk):
    note = get_object_or_404(Notification, pk=pk, recipient=request.user)
    note.is_read = True
    note.save(update_fields=['is_read'])
    return Response({'detail': 'Notification marked as read.'})

