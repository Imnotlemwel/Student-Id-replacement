from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        PUBLIC = 'public', 'Public User'
        OSAS = 'osas', 'OSAS Admin'
        DEPARTMENT_HEAD = 'department_head', 'Department Head'
        STUDIO = 'studio', 'ID Studio'

    class Department(models.TextChoices):
        BSIT = 'BSIT', 'BSIT'
        BSPA = 'BSPA', 'BSPA'
        BSE = 'BSE', 'BSE'
        BSA = 'BSA', 'BSA'
        BSAIS = 'BSAIS', 'BSAIS'
        DHRS = 'DHRS', 'DHRS'
        BSSW = 'BSSW', 'BSSW'
        ABELS = 'ABELS', 'ABELS'

    role = models.CharField(max_length=24, choices=Role.choices, default=Role.PUBLIC)
    student_id = models.CharField(max_length=40, blank=True)
    department = models.CharField(max_length=10, choices=Department.choices, blank=True)
    must_change_password = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.is_superuser and self.role == self.Role.PUBLIC:
            self.role = self.Role.OSAS
        super().save(*args, **kwargs)

