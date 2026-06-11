from django.db import models

from documents.models import CompanyDocument
from employees.models import Employee


class AccessLog(models.Model):
    SUCCESS = "success"
    FAILED = "failed"
    DENIED = "denied"

    RESULT_CHOICES = [
        (SUCCESS, "Success"),
        (FAILED, "Failed"),
        (DENIED, "Denied"),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, blank=True, null=True, related_name="access_logs")
    action = models.CharField(max_length=80)
    document = models.ForeignKey(CompanyDocument, on_delete=models.SET_NULL, blank=True, null=True, related_name="access_logs")
    result = models.CharField(max_length=20, choices=RESULT_CHOICES)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} - {self.result} - {self.created_at:%Y-%m-%d %H:%M}"
