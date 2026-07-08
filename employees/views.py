from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from access_logs.models import AccessLog
from access_requests.models import AccessRequest
from departments.models import Department
from documents.models import CompanyDocument
from face_auth.services import extract_face_embedding, find_matching_employee, image_from_data_url
from .forms import EmployeeForm
from .models import Employee
from .services import generate_employee_matricule


@login_required
def employee_list(request):
    employees = Employee.objects.select_related("department")
    query = request.GET.get("q", "")
    department_id = request.GET.get("department", "")
    status = request.GET.get("status", "")
    if query:
        from django.db.models import Q

        employees = employees.filter(Q(first_name__icontains=query) | Q(last_name__icontains=query) | Q(matricule__icontains=query))
    if department_id:
        employees = employees.filter(department_id=department_id)
    if status:
        employees = employees.filter(status=status)
    return render(request, "admin_panel/employee_list.html", {
        "employees": employees,
        "departments": Department.objects.all(),
        "status_choices": Employee.STATUS_CHOICES,
    })


def _save_employee_form(request, form, template, employee=None):
    if form.is_valid():
        instance = form.save(commit=False)
        if not instance.matricule:
            instance.matricule = generate_employee_matricule(instance)
        capture = form.cleaned_data.get("face_capture")
        photo = form.cleaned_data.get("photo")
        try:
            if capture:
                image_file = image_from_data_url(capture)
                instance.face_data = extract_face_embedding(image_file)
                image_file.seek(0)
                instance.photo.save(f"{instance.matricule}-capture.jpg", image_file, save=False)
            elif photo:
                instance.face_data = extract_face_embedding(photo)
                photo.seek(0)
            elif not instance.face_data:
                form.add_error("photo", "Please upload a face photo or capture the employee face with the camera.")
                return render(request, template, {"form": form, "employee": employee})
            duplicate_employee, duplicate_score = find_matching_employee(instance.face_data, exclude_employee_id=instance.pk)
            if duplicate_employee:
                form.add_error("face_capture", f"This face is already registered for {duplicate_employee.full_name} ({duplicate_employee.matricule}).")
                messages.error(request, f"Duplicate face detected. This biometric identity already belongs to {duplicate_employee.full_name}.")
                return render(request, template, {"form": form, "employee": employee})
        except Exception as exc:
            form.add_error("face_capture", f"Face registration failed: {exc}")
            messages.error(request, "Face registration failed. Please use a clear, well-lit face photo or capture again.")
            return render(request, template, {"form": form, "employee": employee})
        instance.save()
        messages.success(request, f"Employee profile saved. Generated matricule: {instance.matricule}.")
        return redirect("employees:list")
    if request.method == "POST":
        first_error = None
        for field_name, errors in form.errors.items():
            if errors:
                first_error = f"{field_name}: {errors[0]}"
                break
        if first_error:
            messages.error(request, f"Employee registration was not saved: {first_error}")
        else:
            messages.error(request, "Employee registration was not saved. Please review the highlighted form errors.")
    return render(request, template, {"form": form, "employee": employee})


@login_required
def employee_create(request):
    form = EmployeeForm(request.POST or None, request.FILES or None)
    return _save_employee_form(request, form, "admin_panel/employee_form.html")


@login_required
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    form = EmployeeForm(request.POST or None, request.FILES or None, instance=employee)
    return _save_employee_form(request, form, "admin_panel/employee_form.html", employee)


@login_required
def employee_detail(request, pk):
    employee = get_object_or_404(Employee.objects.select_related("department"), pk=pk)
    access_logs_qs = AccessLog.objects.filter(employee=employee).select_related("document")
    access_requests_qs = AccessRequest.objects.filter(employee=employee).select_related("document", "document__department", "reviewed_by")
    access_logs = access_logs_qs[:8]
    access_requests = access_requests_qs[:6]
    recent_documents = list(CompanyDocument.objects.filter(access_logs__employee=employee).select_related("department").annotate(
        access_count=Count("access_logs")
    ).distinct()[:6])
    successful_logins = access_logs_qs.filter(action="face_login", result=AccessLog.SUCCESS)
    denied_actions = access_logs_qs.filter(result=AccessLog.DENIED)

    return render(request, "admin_panel/employee_detail.html", {
        "employee": employee,
        "total_logs": access_logs_qs.count(),
        "successful_logins": successful_logins.count(),
        "denied_actions": denied_actions.count(),
        "pending_requests": access_requests_qs.filter(status=AccessRequest.PENDING).count(),
        "approved_requests": access_requests_qs.filter(status=AccessRequest.APPROVED).count(),
        "documents_touched": len(recent_documents),
        "latest_successful_login": successful_logins.first(),
        "latest_activity": access_logs_qs.first(),
        "latest_request": access_requests_qs.first(),
        "access_logs": access_logs,
        "access_requests": access_requests,
        "recent_documents": recent_documents,
    })


@login_required
def employee_toggle_status(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    employee.status = Employee.ACTIVE if employee.status == Employee.BLOCKED else Employee.BLOCKED
    employee.save(update_fields=["status", "updated_at"])
    messages.info(request, f"{employee.full_name} status changed to {employee.get_status_display()}.")
    return redirect("employees:list")


@login_required
def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == "POST":
        employee.delete()
        messages.success(request, "Employee deleted.")
        return redirect("employees:list")
    return render(request, "admin_panel/confirm_delete.html", {"object": employee, "cancel_url": "employees:list"})
