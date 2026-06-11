from django.conf import settings
from django.db import models
from django.utils import timezone

from documents.models import CompanyDocument
from employees.models import Employee


class AccessRequest(models.Model):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (APPROVED, "Approved"),
        (REJECTED, "Rejected"),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="access_requests")
    document = models.ForeignKey(CompanyDocument, on_delete=models.CASCADE, related_name="access_requests")
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    admin_comment = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    access_expires_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["employee", "document", "status"])]

    def __str__(self):
        return f"{self.employee} -> {self.document} ({self.status})"

    @property
    def is_currently_approved(self):
        if self.status != self.APPROVED:
            return False
        return not self.access_expires_at or self.access_expires_at > timezone.now()
