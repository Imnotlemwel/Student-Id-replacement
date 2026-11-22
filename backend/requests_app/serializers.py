from django.core.validators import FileExtensionValidator
from django.utils import timezone
from rest_framework import serializers
from .models import (Notification, ReplacementRequest, StatusHistory,
                     validate_upload_content, validate_upload_size)


class StatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.username', read_only=True, default='System')

    class Meta:
        model = StatusHistory
        fields = ('id', 'from_status', 'to_status', 'remarks', 'changed_by_name', 'created_at')


class ReplacementRequestSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    student_username = serializers.CharField(source='student.username', read_only=True)
    student_first_name = serializers.CharField(source='student.first_name', read_only=True)
    student_profile_last_name = serializers.CharField(source='student.last_name', read_only=True)
    student_id_number = serializers.CharField(source='student.student_id', read_only=True)
    student_department = serializers.CharField(source='student.department', read_only=True)
    department_signed_by_name = serializers.SerializerMethodField()
    signed_letter = serializers.FileField(write_only=True, required=False, allow_null=True,
        validators=[FileExtensionValidator(['pdf', 'jpg', 'jpeg', 'png']),
                    validate_upload_size, validate_upload_content])
    history = StatusHistorySerializer(many=True, read_only=True)
    signed_letter_url = serializers.SerializerMethodField()
    letter_download_url = serializers.SerializerMethodField()

    def get_signed_letter_url(self, instance):
        if not instance.signed_letter:
            return None
        request = self.context.get('request')
        path = f'/api/requests/{instance.pk}/letter/'
        return request.build_absolute_uri(path) if request else path

    def get_letter_download_url(self, instance):
        request = self.context.get('request')
        path = f'/api/requests/{instance.pk}/letter/'
        return request.build_absolute_uri(path) if request else path

    def get_department_signed_by_name(self, instance):
        if not instance.department_signed_by:
            return ''
        return instance.department_signed_by.get_full_name() or instance.department_signed_by.username

    class Meta:
        model = ReplacementRequest
        fields = ('id', 'student', 'student_name', 'student_username', 'student_first_name',
                  'student_profile_last_name', 'student_id_number',
                  'student_department', 'loss_type', 'explanation',
                  'signed_letter', 'signed_letter_url', 'letter_text', 'letter_download_url',
                  'studio_form_student_id', 'studio_form_department', 'course_year', 'lrn_number',
                  'student_last_name', 'student_given_name', 'middle_initial', 'birth_date',
                  'contact_number', 'academic_year', 'contact_person', 'contact_person_number',
                  'contact_person_address', 'student_signature_name', 'studio_form_submitted',
                  'studio_form_submitted_at',
                  'status', 'control_number', 'department_endorsed', 'department_signed_by_name', 'department_signed_at',
                  'department_remarks', 'osas_remarks', 'history', 'created_at', 'updated_at')
        read_only_fields = ('student', 'status', 'control_number', 'department_endorsed',
                            'department_remarks', 'osas_remarks', 'letter_text', 'studio_form_student_id',
                            'studio_form_department', 'course_year', 'lrn_number', 'student_last_name',
                            'student_given_name', 'middle_initial', 'birth_date', 'contact_number',
                            'academic_year', 'contact_person', 'contact_person_number',
                            'contact_person_address', 'student_signature_name', 'studio_form_submitted',
                            'studio_form_submitted_at', 'created_at', 'updated_at')
        read_only_fields = read_only_fields + ('department_signed_by_name', 'department_signed_at')

    def validate(self, attrs):
        if self.instance is None:
            student = self.context['request'].user
            if not student.student_id:
                raise serializers.ValidationError({'student_id': 'Add your Student ID to your profile before requesting a replacement.'})
            if not student.department:
                raise serializers.ValidationError({'department': 'Select your department in your profile before submitting.'})
        return attrs

    def create(self, validated_data):
        request = self.context['request']
        student = request.user
        full_name = student.get_full_name() or student.username
        loss_type = dict(ReplacementRequest.LossType.choices)[validated_data['loss_type']].lower()
        letter_text = (
            'LETTER OF EXPLANATION FOR STUDENT ID REPLACEMENT\n\n'
            f'Date: {timezone.localdate().strftime("%B %d, %Y")}\n'
            f'To: Department Head, {student.department}\n'
            'Dalubhasaan ng Lungsod ng Lucena\n\n'
            'Dear Department Head,\n\n'
            f'I am {full_name}, Student ID {student.student_id}, from {student.department}. '
            f'I am requesting a replacement Student ID because my ID was {loss_type}.\n\n'
            f'{validated_data["explanation"].strip()}\n\n'
            'I certify that the information above is true and respectfully request your review '
            'and approval of my replacement ID request.\n\n'
            'Respectfully,\n\n'
            f'{full_name}\nStudent ID: {student.student_id}\nDepartment: {student.department}\n\n'
            'Department Head review: ______________________________\n'
            'Signature / approval and date\n'
        )
        instance = ReplacementRequest.objects.create(
            student=student,
            status=ReplacementRequest.Status.DEPARTMENT_REVIEW,
            letter_text=letter_text,
            **validated_data,
        )
        StatusHistory.objects.create(request=instance, changed_by=request.user,
                                     to_status=instance.status, remarks='Request submitted.')
        Notification.objects.create(recipient=request.user, request=instance,
                                    message='Your replacement request was submitted.')
        return instance

    def update(self, instance, validated_data):
        # A corrected request can be resubmitted with an updated explanation or letter.
        if instance.status != ReplacementRequest.Status.NEEDS_CORRECTION:
            raise serializers.ValidationError('Only requests needing correction can be edited.')
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.status = ReplacementRequest.Status.DEPARTMENT_REVIEW
        instance.osas_remarks = ''
        instance.department_endorsed = False
        instance.department_signed_by = None
        instance.department_signed_at = None
        instance.department_remarks = ''
        student = instance.student
        full_name = student.get_full_name() or student.username
        loss_type = dict(ReplacementRequest.LossType.choices)[instance.loss_type].lower()
        instance.letter_text = (
            'LETTER OF EXPLANATION FOR STUDENT ID REPLACEMENT\n\n'
            f'Date: {timezone.localdate().strftime("%B %d, %Y")}\n'
            f'To: Department Head, {student.department}\n'
            'Dalubhasaan ng Lungsod ng Lucena\n\nDear Department Head,\n\n'
            f'I am {full_name}, Student ID {student.student_id}, from {student.department}. '
            f'I am requesting a replacement Student ID because my ID was {loss_type}.\n\n'
            f'{instance.explanation.strip()}\n\n'
            'I certify that the information above is true and respectfully request your review '
            'and approval of my replacement ID request.\n\nRespectfully,\n\n'
            f'{full_name}\nStudent ID: {student.student_id}\nDepartment: {student.department}\n\n'
            'Department Head review: ______________________________\nSignature / approval and date\n'
        )
        instance.save()
        StatusHistory.objects.create(request=instance, changed_by=self.context['request'].user,
                                     from_status=ReplacementRequest.Status.NEEDS_CORRECTION,
                                     to_status=instance.status, remarks='Corrected request resubmitted.')
        Notification.objects.create(recipient=instance.student, request=instance,
                                    message='Your corrected explanation letter was sent to your Department Head for review.')
        return instance


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'request', 'message', 'is_read', 'created_at')
        read_only_fields = fields


class StudioFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReplacementRequest
        fields = ('course_year', 'lrn_number', 'student_last_name', 'student_given_name',
                  'middle_initial', 'birth_date', 'contact_number', 'academic_year',
                  'contact_person', 'contact_person_number', 'contact_person_address',
                  'student_signature_name')

    def validate(self, attrs):
        required_fields = {
            'course_year': 'Course and year', 'lrn_number': 'LRN number',
            'student_last_name': 'Last name', 'student_given_name': 'Given name',
            'birth_date': 'Birth date', 'contact_number': 'Contact number',
            'academic_year': 'Academic year', 'contact_person': 'Contact person',
            'contact_person_number': "Contact person's number",
            'contact_person_address': "Contact person's address",
            'student_signature_name': 'Printed name for student signature',
        }
        missing = [label for field, label in required_fields.items() if not attrs.get(field)]
        if missing:
            raise serializers.ValidationError({'detail': 'Please complete: ' + ', '.join(missing)})
        lrn = str(attrs.get('lrn_number', '')).strip()
        if not lrn.isdigit() or len(lrn) != 12:
            raise serializers.ValidationError({'lrn_number': 'LRN must contain exactly 12 digits.'})
        for field in ('contact_number', 'contact_person_number'):
            phone = str(attrs.get(field, '')).strip()
            digits = ''.join(character for character in phone if character.isdigit())
            if not 7 <= len(digits) <= 15 or any(character not in '+0123456789 ()-' for character in phone):
                raise serializers.ValidationError({field: 'Enter a valid phone number (7 to 15 digits).'})
        if attrs['birth_date'] > timezone.localdate():
            raise serializers.ValidationError({'birth_date': 'Birth date cannot be in the future.'})
        return attrs

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.studio_form_student_id = instance.student.student_id
        instance.studio_form_department = instance.student.department
        instance.studio_form_submitted = True
        instance.studio_form_submitted_at = timezone.now()
        if instance.status in (ReplacementRequest.Status.STUDENT_FORM, ReplacementRequest.Status.NEEDS_CORRECTION):
            instance.status = ReplacementRequest.Status.UNDER_REVIEW
        instance.save()
        return instance

