from functools import wraps

from django.shortcuts import redirect

from .models import Employee


def employee_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        employee_id = request.session.get("employee_id")
        if not employee_id:
            return redirect("face_auth:login")
        try:
            request.employee = Employee.objects.select_related("department").get(id=employee_id, status=Employee.ACTIVE)
        except Employee.DoesNotExist:
            request.session.pop("employee_id", None)
            return redirect("face_auth:login")
        return view_func(request, *args, **kwargs)

    return wrapper
