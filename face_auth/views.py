from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from access_logs.models import AccessLog
from access_logs.utils import log_access
from employees.models import Employee
from .services import image_from_data_url, recognize_employee


@ensure_csrf_cookie
def face_login(request):
    if request.session.get("employee_id"):
        return redirect("documents:employee_dashboard")
    return render(request, "employee/face_login.html")


def welcome(request):
    return render(request, "public/welcome.html")


@require_POST
def face_scan(request):
    image_data = request.POST.get("image")
    if not image_data:
        log_access(request, "face_login", AccessLog.FAILED)
        return JsonResponse({"ok": False, "message": "No camera image received."}, status=400)

    try:
        employee, score = recognize_employee(image_from_data_url(image_data))
    except Exception as exc:
        log_access(request, "face_login", AccessLog.FAILED)
        return JsonResponse({"ok": False, "message": str(exc)}, status=400)

    if not employee:
        log_access(request, "face_login", AccessLog.FAILED)
        return JsonResponse({"ok": False, "message": "Face not recognized. Contact the administrator."}, status=403)
    if employee.status != Employee.ACTIVE:
        log_access(request, "face_login", AccessLog.DENIED, employee=employee)
        return JsonResponse({"ok": False, "message": f"Account is {employee.get_status_display()}."}, status=403)

    request.session["employee_id"] = employee.id
    log_access(request, "face_login", AccessLog.SUCCESS, employee=employee)
    return JsonResponse({"ok": True, "redirect": "/documents/portal/", "score": round(score, 3)})


def employee_logout(request):
    request.session.pop("employee_id", None)
    return redirect("face_auth:login")
