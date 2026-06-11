from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import render

from access_logs.models import AccessLog
from access_requests.models import AccessRequest
from departments.models import Department
from documents.models import CompanyDocument
from employees.models import Employee


@login_required
def admin_dashboard(request):
    total_logs = AccessLog.objects.count()
    success_logs = AccessLog.objects.filter(result=AccessLog.SUCCESS).count()
    denied_logs = AccessLog.objects.filter(result=AccessLog.DENIED).count()
    failed_logs = AccessLog.objects.filter(result=AccessLog.FAILED).count()
    request_count = AccessRequest.objects.count()
    max_activity = max(success_logs, denied_logs, failed_logs, request_count, 1)

    activity_metrics = [
        {
            "label": "Accepted",
            "value": success_logs,
            "height": max(18, int(success_logs / max_activity * 100)),
            "tone": "success",
        },
        {
            "label": "Denied",
            "value": denied_logs,
            "height": max(18, int(denied_logs / max_activity * 100)),
            "tone": "denied",
        },
        {
            "label": "Failed",
            "value": failed_logs,
            "height": max(18, int(failed_logs / max_activity * 100)),
            "tone": "failed",
        },
        {
            "label": "Requests",
            "value": request_count,
            "height": max(18, int(request_count / max_activity * 100)),
            "tone": "request",
        },
    ]

    context = {
        "total_employees": Employee.objects.count(),
        "active_employees": Employee.objects.filter(status=Employee.ACTIVE).count(),
        "departments": Department.objects.count(),
        "documents": CompanyDocument.objects.filter(is_active=True).count(),
        "pending_requests": AccessRequest.objects.filter(status=AccessRequest.PENDING).count(),
        "failed_logins": AccessLog.objects.filter(action="face_login", result=AccessLog.FAILED).count(),
        "total_logs": total_logs,
        "success_logs": success_logs,
        "denied_logs": denied_logs,
        "activity_metrics": activity_metrics,
        "recent_logs": AccessLog.objects.select_related("employee", "document")[:10],
        "live_auth_logs": AccessLog.objects.filter(action="face_login").select_related("employee")[:5],
        "department_breakdown": Department.objects.annotate(employee_count=Count("employees"))[:6],
    }
    return render(request, "admin_panel/dashboard.html", context)
