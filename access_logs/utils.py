from .models import AccessLog


def client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_access(request, action, result, employee=None, document=None):
    return AccessLog.objects.create(
        employee=employee,
        action=action,
        document=document,
        result=result,
        ip_address=client_ip(request),
        user_agent=request.META.get("HTTP_USER_AGENT", "")[:1000],
    )
