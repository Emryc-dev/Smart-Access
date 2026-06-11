from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render

from .models import AccessLog


@login_required
def log_list(request):
    logs = AccessLog.objects.select_related("employee", "document")
    result = request.GET.get("result", "")
    action = request.GET.get("action", "")
    query = request.GET.get("q", "")
    if query:
        logs = logs.filter(
            Q(employee__first_name__icontains=query)
            | Q(employee__last_name__icontains=query)
            | Q(employee__matricule__icontains=query)
            | Q(document__title__icontains=query)
            | Q(ip_address__icontains=query)
            | Q(user_agent__icontains=query)
        )
    if result:
        logs = logs.filter(result=result)
    if action:
        logs = logs.filter(action__icontains=action)
    return render(request, "admin_panel/access_log_list.html", {"logs": logs, "result_choices": AccessLog.RESULT_CHOICES})
