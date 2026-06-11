from django.utils import timezone

from access_requests.models import AccessRequest
from .models import CompanyDocument


def has_document_access(employee, document):
    if not document.is_active:
        return False
    if document.confidentiality_level == CompanyDocument.PUBLIC_INTERNAL:
        return True
    if employee.department_id == document.department_id:
        return True
    return AccessRequest.objects.filter(
        employee=employee,
        document=document,
        status=AccessRequest.APPROVED,
    ).filter(access_expires_at__isnull=True).exists() or AccessRequest.objects.filter(
        employee=employee,
        document=document,
        status=AccessRequest.APPROVED,
        access_expires_at__gt=timezone.now(),
    ).exists()
