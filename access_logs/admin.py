from django.contrib import admin

from .models import AccessLog


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ("action", "result", "employee", "document", "ip_address", "created_at")
    list_filter = ("result", "action")
    search_fields = ("employee__first_name", "employee__last_name", "document__title", "ip_address")
