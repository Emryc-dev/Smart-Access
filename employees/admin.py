from django.contrib import admin

from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "matricule", "department", "position", "status")
    list_filter = ("department", "status")
    search_fields = ("first_name", "last_name", "email", "matricule")
