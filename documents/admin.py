from django.contrib import admin

from .models import CompanyDocument, DocumentVersion


@admin.register(CompanyDocument)
class CompanyDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "department", "confidentiality_level", "is_active", "created_at")
    list_filter = ("department", "confidentiality_level", "is_active")
    search_fields = ("title", "description")


@admin.register(DocumentVersion)
class DocumentVersionAdmin(admin.ModelAdmin):
    list_display = ("document", "edited_by_employee", "edited_by_admin", "created_at", "comment")
    list_filter = ("created_at",)
    search_fields = ("document__title", "edited_by_employee__first_name", "edited_by_employee__last_name", "comment")
