from django.contrib import admin

from .models import AccessRequest


@admin.register(AccessRequest)
class AccessRequestAdmin(admin.ModelAdmin):
    list_display = ("employee", "document", "status", "created_at", "reviewed_at")
    list_filter = ("status", "document__department")
    search_fields = ("employee__first_name", "employee__last_name", "document__title")
