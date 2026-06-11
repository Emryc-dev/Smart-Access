from django.conf import settings
from django.db import models

from departments.models import Department


def document_upload_path(instance, filename):
    return f"documents/{instance.department_id or 'unassigned'}/{filename}"


class CompanyDocument(models.Model):
    PUBLIC_INTERNAL = "public_internal"
    CONFIDENTIAL = "confidential"
    HIGHLY_CONFIDENTIAL = "highly_confidential"

    CONFIDENTIALITY_CHOICES = [
        (PUBLIC_INTERNAL, "Public internal"),
        (CONFIDENTIAL, "Confidential"),
        (HIGHLY_CONFIDENTIAL, "Highly confidential"),
    ]

    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to=document_upload_path)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="documents")
    confidentiality_level = models.CharField(max_length=40, choices=CONFIDENTIALITY_CHOICES, default=CONFIDENTIAL)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


def document_version_path(instance, filename):
    return f"document_versions/{instance.document_id}/{filename}"


class DocumentVersion(models.Model):
    document = models.ForeignKey(CompanyDocument, on_delete=models.CASCADE, related_name="versions")
    file = models.FileField(upload_to=document_version_path)
    edited_by_employee = models.ForeignKey(
        "employees.Employee",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="document_versions",
    )
    edited_by_admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="document_versions",
    )
    comment = models.CharField(max_length=220, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.document} version {self.created_at:%Y-%m-%d %H:%M}"
