from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from PIL import Image, UnidentifiedImageError


def signed_letter_path(instance, filename):
    return f'replacement_letters/user_{instance.student_id}/{filename}'


def validate_upload_size(upload):
    from django.core.exceptions import ValidationError
    if upload.size > 5 * 1024 * 1024:
        raise ValidationError('File must be 5 MB or smaller.')


def validate_upload_content(upload):
    from django.core.exceptions import ValidationError
    from pathlib import Path
    extension = Path(upload.name).suffix.lower()
    try:
        if extension == '.pdf':
            if upload.read(5) != b'%PDF-':
                raise ValidationError('The uploaded file is not a valid PDF.')
        else:
            image = Image.open(upload)
            expected = {'jpg': 'JPEG', 'jpeg': 'JPEG', 'png': 'PNG'}[extension.lstrip('.')]
            if image.format != expected:
                raise ValidationError('The file content does not match its extension.')
            image.verify()
    except (OSError, UnidentifiedImageError, KeyError) as error:
        raise ValidationError('Upload a valid PDF, JPG, or PNG file.') from error
    finally:
        upload.seek(0)


class ReplacementRequest(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = 'submitted', 'Submitted'
        DEPARTMENT_REVIEW = 'department_review', 'For Department Review'
        DEPARTMENT_SIGNED = 'department_signed', 'Signed by Department Head'
        OSAS_FORM_REQUESTED = 'osas_form_requested', 'Waiting for OSAS Form'
        STUDENT_FORM = 'student_form', 'Student Filling OSAS Form'
        UNDER_REVIEW = 'under_review', 'Under Review'
        NEEDS_CORRECTION = 'needs_correction', 'Needs Correction'
        APPROVED = 'approved', 'Approved'
        FOR_STUDIO = 'for_studio_processing', 'For Studio Processing'
        READY = 'ready_for_pickup', 'Ready for Pickup'
        COMPLETED = 'completed', 'Completed'
        REJECTED = 'rejected', 'Rejected'

    class LossType(models.TextChoices):
        LOST = 'lost', 'Lost'
        DAMAGED = 'damaged', 'Damaged'

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='replacement_requests')
    loss_type = models.CharField(max_length=12, choices=LossType.choices)
    explanation = models.TextField()
    letter_text = models.TextField(blank=True)
    studio_form_student_id = models.CharField(max_length=40, blank=True)
    studio_form_department = models.CharField(max_length=10, blank=True)
    course_year = models.CharField(max_length=120, blank=True)
    lrn_number = models.CharField(max_length=40, blank=True)
    student_last_name = models.CharField(max_length=120, blank=True)
    student_given_name = models.CharField(max_length=120, blank=True)
    middle_initial = models.CharField(max_length=8, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    contact_number = models.CharField(max_length=32, blank=True)
    academic_year = models.CharField(max_length=32, blank=True)
    contact_person = models.CharField(max_length=160, blank=True)
    contact_person_number = models.CharField(max_length=32, blank=True)
    contact_person_address = models.TextField(blank=True)
    student_signature_name = models.CharField(max_length=260, blank=True)
    studio_form_submitted = models.BooleanField(default=False)
    studio_form_submitted_at = models.DateTimeField(null=True, blank=True)
    signed_letter = models.FileField(
        upload_to=signed_letter_path, blank=True,
        validators=[FileExtensionValidator(['pdf', 'jpg', 'jpeg', 'png']),
                    validate_upload_size, validate_upload_content],
    )
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.SUBMITTED)
    control_number = models.CharField(max_length=16, unique=True, blank=True, null=True)
    department_endorsed = models.BooleanField(default=False)
    department_signed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='signed_replacement_letters',
    )
    department_signed_at = models.DateTimeField(null=True, blank=True)
    department_signature = models.ImageField(upload_to='department_signatures/', blank=True, null=True)
    department_remarks = models.TextField(blank=True)
    osas_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'Request #{self.pk} by {self.student}'


class ControlSequence(models.Model):
    key = models.CharField(max_length=20, primary_key=True, default='replacement')
    last_value = models.PositiveIntegerField(default=0)


class StatusHistory(models.Model):
    request = models.ForeignKey(ReplacementRequest, on_delete=models.CASCADE, related_name='history')
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    from_status = models.CharField(max_length=32, blank=True)
    to_status = models.CharField(max_length=32, choices=ReplacementRequest.Status.choices)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('created_at',)


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    request = models.ForeignKey(ReplacementRequest, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)
