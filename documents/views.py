import json
from urllib.request import urlopen

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.files.base import ContentFile
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.csrf import csrf_exempt

from access_logs.models import AccessLog
from access_logs.utils import log_access
from access_requests.models import AccessRequest
from departments.models import Department
from employees.decorators import employee_required
from .file_services import document_filename, document_kind, document_mimetype, read_text_document
from .forms import CompanyDocumentForm
from .models import CompanyDocument, DocumentVersion
from .services import has_document_access


def _onlyoffice_document_type(extension):
    if extension in {"doc", "docx", "odt"}:
        return "word"
    if extension in {"xls", "xlsx", "ods"}:
        return "cell"
    return "slide"


def _onlyoffice_config(request, document, user_id, user_name):
    file_token = signing.dumps({"document_id": document.id, "purpose": "onlyoffice-file"})
    callback_token = signing.dumps({"document_id": document.id, "purpose": "onlyoffice-callback"})
    file_url = request.build_absolute_uri(reverse("documents:onlyoffice_file", args=[file_token]))
    callback_url = request.build_absolute_uri(reverse("documents:onlyoffice_callback", args=[callback_token]))
    extension = document.file.name.rsplit(".", 1)[-1].lower()
    return {
        "document": {
            "fileType": extension,
            "key": f"document-{document.id}-{document.updated_at.timestamp():.0f}",
            "title": document_filename(document),
            "url": file_url,
        },
        "documentType": _onlyoffice_document_type(extension),
        "editorConfig": {
            "callbackUrl": callback_url,
            "lang": "fr",
            "mode": "edit",
            "user": {"id": str(user_id), "name": user_name},
        },
        "height": "760px",
        "width": "100%",
    }


@login_required
def document_list(request):
    documents = CompanyDocument.objects.select_related("department", "uploaded_by")
    query = request.GET.get("q", "")
    department_id = request.GET.get("department", "")
    confidentiality = request.GET.get("confidentiality", "")
    active = request.GET.get("active", "")
    if query:
        documents = documents.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(department__name__icontains=query)
        )
    if department_id:
        documents = documents.filter(department_id=department_id)
    if confidentiality:
        documents = documents.filter(confidentiality_level=confidentiality)
    if active in {"true", "false"}:
        documents = documents.filter(is_active=(active == "true"))
    return render(request, "admin_panel/document_list.html", {
        "documents": documents,
        "departments": Department.objects.all(),
        "confidentiality_choices": CompanyDocument.CONFIDENTIALITY_CHOICES,
    })


@login_required
def document_create(request):
    form = CompanyDocumentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        document = form.save(commit=False)
        document.uploaded_by = request.user
        document.save()
        messages.success(request, "Document uploaded and secured.")
        return redirect("documents:list")
    return render(request, "admin_panel/document_form.html", {"form": form})


@login_required
def document_update(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk)
    form = CompanyDocumentForm(request.POST or None, request.FILES or None, instance=document)
    if form.is_valid():
        form.save()
        messages.success(request, "Document updated.")
        return redirect("documents:list")
    return render(request, "admin_panel/document_form.html", {"form": form, "document": document})


@login_required
def document_delete(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk)
    if request.method == "POST":
        document.delete()
        messages.success(request, "Document deleted.")
        return redirect("documents:list")
    return render(request, "admin_panel/confirm_delete.html", {"object": document, "cancel_url": "documents:list"})


@login_required
def admin_document_detail(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk)
    log_access(request, "admin_document_opened", AccessLog.SUCCESS, document=document)
    return render(request, "admin_panel/document_detail.html", {
        "document": document,
        "document_kind": document_kind(document),
        "mimetype": document_mimetype(document),
        "versions": document.versions.select_related("edited_by_employee", "edited_by_admin")[:6],
    })


@login_required
@xframe_options_sameorigin
def admin_secure_inline_view(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk)
    log_access(request, "admin_document_previewed", AccessLog.SUCCESS, document=document)
    return FileResponse(document.file.open("rb"), as_attachment=False, filename=document_filename(document), content_type=document_mimetype(document))


@login_required
def admin_secure_download(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk)
    log_access(request, "admin_document_downloaded", AccessLog.SUCCESS, document=document)
    return FileResponse(document.file.open("rb"), as_attachment=True, filename=document_filename(document))


@login_required
def admin_edit_text_document(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk)
    if document_kind(document) != "text":
        messages.error(request, "This file type cannot be edited directly in Smart Access.")
        return redirect("documents:admin_document_detail", pk=document.pk)
    if request.method == "POST":
        content = request.POST.get("content", "")
        filename = document_filename(document)
        DocumentVersion.objects.create(
            document=document,
            file=ContentFile(content.encode("utf-8"), name=filename),
            edited_by_admin=request.user,
            comment="Text edit from admin console",
        )
        document.file.save(filename, ContentFile(content.encode("utf-8")), save=True)
        log_access(request, "admin_document_edited", AccessLog.SUCCESS, document=document)
        messages.success(request, "Document saved and versioned.")
        return redirect("documents:admin_document_detail", pk=document.pk)
    content, encoding = read_text_document(document)
    return render(request, "admin_panel/text_editor.html", {"document": document, "content": content, "encoding": encoding})


@login_required
def admin_onlyoffice_editor(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk)
    if document_kind(document) != "office":
        messages.error(request, "Only Office-compatible documents can be opened in the online editor.")
        return redirect("documents:admin_document_detail", pk=document.pk)

    document_server_url = getattr(settings, "ONLYOFFICE_DOCUMENT_SERVER_URL", "")
    if not document_server_url:
        return render(request, "admin_panel/onlyoffice_unavailable.html", {"document": document})

    config = _onlyoffice_config(request, document, f"admin-{request.user.id}", request.user.get_username())
    log_access(request, "admin_office_editor_opened", AccessLog.SUCCESS, document=document)
    return render(request, "admin_panel/onlyoffice_editor.html", {
        "document": document,
        "document_server_url": document_server_url.rstrip("/"),
        "config": config,
    })


@employee_required
def employee_dashboard(request):
    employee = request.employee
    department_documents = CompanyDocument.objects.filter(department=employee.department, is_active=True)
    exceptional_documents = CompanyDocument.objects.filter(
        access_requests__employee=employee,
        access_requests__status=AccessRequest.APPROVED,
        is_active=True,
    ).exclude(department=employee.department).distinct()
    locked_documents = CompanyDocument.objects.filter(is_active=True).exclude(department=employee.department).exclude(
        id__in=exceptional_documents.values_list("id", flat=True)
    )
    my_requests = AccessRequest.objects.filter(employee=employee).select_related("document", "document__department")
    pending_requests = my_requests.filter(status=AccessRequest.PENDING).count()
    approved_requests = my_requests.filter(status=AccessRequest.APPROVED).count()
    authorized_count = department_documents.count() + exceptional_documents.count()
    available_document_ids = list(department_documents.values_list("id", flat=True)) + list(exceptional_documents.values_list("id", flat=True))
    available_documents = CompanyDocument.objects.filter(id__in=available_document_ids, is_active=True).select_related("department")[:4]
    recent_access_logs = AccessLog.objects.filter(employee=employee).select_related("document")[:5]
    return render(request, "employee/dashboard.html", {
        "employee": employee,
        "department_documents": department_documents,
        "exceptional_documents": exceptional_documents,
        "available_documents": available_documents,
        "locked_documents": locked_documents,
        "authorized_count": authorized_count,
        "locked_count": locked_documents.count(),
        "pending_requests": pending_requests,
        "approved_requests": approved_requests,
        "recent_requests": my_requests[:3],
        "recent_access_logs": recent_access_logs,
    })


@employee_required
def employee_documents(request):
    employee = request.employee
    query = request.GET.get("q", "")
    confidentiality = request.GET.get("confidentiality", "")
    scope = request.GET.get("scope", "all")
    exceptional_documents = CompanyDocument.objects.filter(
        access_requests__employee=employee,
        access_requests__status=AccessRequest.APPROVED,
        is_active=True,
    ).exclude(department=employee.department).distinct()
    locked_documents = CompanyDocument.objects.filter(is_active=True).exclude(department=employee.department).exclude(
        id__in=exceptional_documents.values_list("id", flat=True)
    )
    department_documents = CompanyDocument.objects.filter(department=employee.department, is_active=True)

    def apply_document_filters(queryset):
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(department__name__icontains=query)
            )
        if confidentiality:
            queryset = queryset.filter(confidentiality_level=confidentiality)
        return queryset

    return render(request, "employee/documents.html", {
        "employee": employee,
        "department_documents": apply_document_filters(department_documents),
        "exceptional_documents": apply_document_filters(exceptional_documents),
        "locked_documents": apply_document_filters(locked_documents),
        "confidentiality_choices": CompanyDocument.CONFIDENTIALITY_CHOICES,
        "scope": scope,
    })


@employee_required
def employee_settings(request):
    recent_login = AccessLog.objects.filter(employee=request.employee, action="face_login", result=AccessLog.SUCCESS).first()
    return render(request, "employee/settings.html", {
        "employee": request.employee,
        "recent_login": recent_login,
    })


@employee_required
def employee_document_detail(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk, is_active=True)
    if not has_document_access(request.employee, document):
        log_access(request, "document_denied", AccessLog.DENIED, employee=request.employee, document=document)
        return render(request, "employee/access_denied.html", {"document": document}, status=403)
    log_access(request, "document_opened", AccessLog.SUCCESS, employee=request.employee, document=document)
    return render(request, "employee/document_detail.html", {
        "document": document,
        "document_kind": document_kind(document),
        "mimetype": document_mimetype(document),
        "versions": document.versions.select_related("edited_by_employee", "edited_by_admin")[:6],
    })


@employee_required
@xframe_options_sameorigin
def secure_inline_view(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk, is_active=True)
    if not has_document_access(request.employee, document):
        log_access(request, "document_denied", AccessLog.DENIED, employee=request.employee, document=document)
        raise Http404("Document not available.")
    log_access(request, "document_previewed", AccessLog.SUCCESS, employee=request.employee, document=document)
    return FileResponse(document.file.open("rb"), as_attachment=False, filename=document_filename(document), content_type=document_mimetype(document))


@employee_required
def edit_text_document(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk, is_active=True)
    if not has_document_access(request.employee, document):
        log_access(request, "document_denied", AccessLog.DENIED, employee=request.employee, document=document)
        return render(request, "employee/access_denied.html", {"document": document}, status=403)
    if document_kind(document) != "text":
        messages.error(request, "This file type cannot be edited directly in Smart Access.")
        return redirect("documents:employee_document_detail", pk=document.pk)

    if request.method == "POST":
        content = request.POST.get("content", "")
        filename = document_filename(document)
        DocumentVersion.objects.create(
            document=document,
            file=ContentFile(content.encode("utf-8"), name=filename),
            edited_by_employee=request.employee,
            comment="Text edit from employee portal",
        )
        document.file.save(filename, ContentFile(content.encode("utf-8")), save=True)
        log_access(request, "document_edited", AccessLog.SUCCESS, employee=request.employee, document=document)
        messages.success(request, "Document saved and versioned.")
        return redirect("documents:employee_document_detail", pk=document.pk)

    content, encoding = read_text_document(document)
    log_access(request, "document_edit_opened", AccessLog.SUCCESS, employee=request.employee, document=document)
    return render(request, "employee/text_editor.html", {"document": document, "content": content, "encoding": encoding})


@employee_required
def onlyoffice_editor(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk, is_active=True)
    if not has_document_access(request.employee, document):
        log_access(request, "document_denied", AccessLog.DENIED, employee=request.employee, document=document)
        return render(request, "employee/access_denied.html", {"document": document}, status=403)
    if document_kind(document) != "office":
        messages.error(request, "Only Office-compatible documents can be opened in the online editor.")
        return redirect("documents:employee_document_detail", pk=document.pk)

    document_server_url = getattr(settings, "ONLYOFFICE_DOCUMENT_SERVER_URL", "")
    if not document_server_url:
        return render(request, "employee/onlyoffice_unavailable.html", {"document": document})

    config = _onlyoffice_config(request, document, f"employee-{request.employee.id}", request.employee.full_name)
    log_access(request, "office_editor_opened", AccessLog.SUCCESS, employee=request.employee, document=document)
    return render(request, "employee/onlyoffice_editor.html", {
        "document": document,
        "document_server_url": document_server_url.rstrip("/"),
        "config": config,
    })


def onlyoffice_file(request, token):
    try:
        payload = signing.loads(token, max_age=3600)
    except signing.BadSignature as exc:
        raise Http404("Invalid document token.") from exc
    if payload.get("purpose") != "onlyoffice-file":
        raise Http404("Invalid document token.")
    document = get_object_or_404(CompanyDocument, pk=payload.get("document_id"), is_active=True)
    return FileResponse(document.file.open("rb"), as_attachment=False, filename=document_filename(document), content_type=document_mimetype(document))


@csrf_exempt
def onlyoffice_callback(request, token):
    if request.method != "POST":
        return HttpResponseBadRequest("POST required.")
    try:
        payload = signing.loads(token, max_age=86400)
    except signing.BadSignature:
        return JsonResponse({"error": 1})
    if payload.get("purpose") != "onlyoffice-callback":
        return JsonResponse({"error": 1})
    document = get_object_or_404(CompanyDocument, pk=payload.get("document_id"), is_active=True)
    data = json.loads(request.body.decode("utf-8") or "{}")
    if data.get("status") in {2, 6} and data.get("url"):
        with urlopen(data["url"], timeout=20) as response:
            content = response.read()
        filename = document_filename(document)
        DocumentVersion.objects.create(
            document=document,
            file=ContentFile(content, name=filename),
            comment="Saved from ONLYOFFICE editor",
        )
        document.file.save(filename, ContentFile(content), save=True)
        log_access(request, "document_edited_onlyoffice", AccessLog.SUCCESS, document=document)
    return JsonResponse({"error": 0})


@employee_required
def secure_download(request, pk):
    document = get_object_or_404(CompanyDocument, pk=pk, is_active=True)
    if not has_document_access(request.employee, document):
        log_access(request, "document_denied", AccessLog.DENIED, employee=request.employee, document=document)
        raise Http404("Document not available.")
    log_access(request, "document_downloaded", AccessLog.SUCCESS, employee=request.employee, document=document)
    return FileResponse(document.file.open("rb"), as_attachment=True, filename=document.file.name.split("/")[-1])
