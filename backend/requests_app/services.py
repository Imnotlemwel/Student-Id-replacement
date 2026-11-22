from django.db import transaction
from django.db.models import F
from .models import ControlSequence, Notification, ReplacementRequest, StatusHistory


@transaction.atomic
def change_status(request_obj, user, status, remarks=''):
    old_status = request_obj.status
    if status == ReplacementRequest.Status.APPROVED and not request_obj.control_number:
        ControlSequence.objects.get_or_create(key='replacement')
        ControlSequence.objects.filter(key='replacement').update(last_value=F('last_value') + 1)
        sequence = ControlSequence.objects.get(key='replacement').last_value
        request_obj.control_number = f'IDR-{sequence:04d}'
    request_obj.status = status
    request_obj.osas_remarks = remarks if user.role == 'osas' else request_obj.osas_remarks
    request_obj.save()
    StatusHistory.objects.create(request=request_obj, changed_by=user, from_status=old_status,
                                 to_status=status, remarks=remarks)
    if status == ReplacementRequest.Status.APPROVED:
        message = 'OSAS approved your form. Please proceed to Life Studio and bring your School ID Endorsement Letter for ID printing.'
    else:
        message = f'Request status updated to {request_obj.get_status_display()}.'
        if remarks:
            message += f' Note: {remarks}'
    Notification.objects.create(recipient=request_obj.student, request=request_obj, message=message)
    return request_obj

