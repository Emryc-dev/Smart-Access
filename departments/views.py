from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DepartmentForm
from .models import Department


@login_required
def department_list(request):
    departments = Department.objects.prefetch_related("employees", "documents")
    query = request.GET.get("q", "")
    if query:
        departments = departments.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(manager_name__icontains=query)
        )
    return render(request, "admin_panel/department_list.html", {"departments": departments})


@login_required
def department_create(request):
    form = DepartmentForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Department created.")
        return redirect("departments:list")
    return render(request, "admin_panel/department_form.html", {"form": form})


@login_required
def department_update(request, pk):
    department = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=department)
    if form.is_valid():
        form.save()
        messages.success(request, "Department updated.")
        return redirect("departments:list")
    return render(request, "admin_panel/department_form.html", {"form": form, "department": department})


@login_required
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == "POST":
        department.delete()
        messages.success(request, "Department deleted.")
        return redirect("departments:list")
    return render(request, "admin_panel/confirm_delete.html", {"object": department, "cancel_url": "departments:list"})
