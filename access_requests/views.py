from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from access_logs.models import AccessLog
from access_logs.utils import log_access
from documents.models import CompanyDocument
from employees.decorators import employee_required
from .forms import AccessRequestForm, AccessReviewForm
from .models import AccessRequest


@login_required
def request_list(request):
    status = request.GET.get("status", "")
    query = request.GET.get("q", "")
    requests = AccessRequest.objects.select_related("employee", "employee__department", "document", "document__department", "reviewed_by")
    if query:
        requests = requests.filter(
            Q(employee__first_name__icontains=query)
            | Q(employee__last_name__icontains=query)
            | Q(employee__matricule__icontains=query)
            | Q(document__title__icontains=query)
            | Q(document__department__name__icontains=query)
            | Q(reason__icontains=query)
        )
    if status:
        requests = requests.filter(status=status)
    return render(request, "admin_panel/access_request_list.html", {"requests": requests, "status_choices": AccessRequest.STATUS_CHOICES})


def _review_request(request, pk, status):
    access_request = get_object_or_404(AccessRequest, pk=pk)
    form = AccessReviewForm(request.POST or None, instance=access_request)
    if request.method == "POST" and form.is_valid():
        access_request = form.save(commit=False)
        access_request.status = status
        access_request.reviewed_by = request.user
        access_request.reviewed_at = timezone.now()
        access_request.save()
        result_action = "access_request_approved" if status == AccessRequest.APPROVED else "access_request_rejected"
        log_access(request, result_action, AccessLog.SUCCESS, employee=access_request.employee, document=access_request.document)
        messages.success(request, f"Request {status}.")
        return redirect("access_requests:list")
    return render(request, "admin_panel/access_request_review.html", {"form": form, "access_request": access_request, "status": status})


@login_required
def approve_request(request, pk):
    return _review_request(request, pk, AccessRequest.APPROVED)


@login_required
def reject_request(request, pk):
    return _review_request(request, pk, AccessRequest.REJECTED)


@employee_required
def employee_request_access(request, document_id):
    document = get_object_or_404(CompanyDocument, pk=document_id, is_active=True)
    duplicate = AccessRequest.objects.filter(employee=request.employee, document=document, status=AccessRequest.PENDING).exists()
    if duplicate:
        messages.info(request, "A pending request already exists for this document.")
        return redirect("access_requests:my_requests")
    form = AccessRequestForm(request.POST or None)
    if form.is_valid():
        access_request = form.save(commit=False)
        access_request.employee = request.employee
        access_request.document = document
        access_request.save()
        log_access(request, "access_request_submitted", AccessLog.SUCCESS, employee=request.employee, document=document)
        messages.success(request, "Access request submitted.")
        return redirect("access_requests:my_requests")
    return render(request, "employee/request_access.html", {"form": form, "document": document})


@employee_required
def my_requests(request):
    requests = AccessRequest.objects.filter(employee=request.employee).select_related("document", "document__department")
    query = request.GET.get("q", "")
    status = request.GET.get("status", "")
    if query:
        requests = requests.filter(
            Q(document__title__icontains=query)
            | Q(document__department__name__icontains=query)
            | Q(reason__icontains=query)
            | Q(admin_comment__icontains=query)
        )
    if status:
        requests = requests.filter(status=status)
    return render(request, "employee/my_requests.html", {
        "requests": requests,
        "employee": request.employee,
        "status_choices": AccessRequest.STATUS_CHOICES,
    })
