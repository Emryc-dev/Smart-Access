from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from departments.models import Department
from documents.models import CompanyDocument
from employees.models import Employee


class Command(BaseCommand):
    help = "Create demo departments, an admin user, employees, and sample document rows."

    def handle(self, *args, **options):
        User = get_user_model()
        admin, created = User.objects.get_or_create(username="admin", defaults={"email": "admin@smartaccess.local", "is_staff": True, "is_superuser": True})
        admin.email = "admin@smartaccess.local"
        admin.is_staff = True
        admin.is_superuser = True
        admin.is_active = True
        admin.set_password("admin12345")
        admin.save()

        departments = [
            ("Finance", "Budgets, payroll, procurement, and financial risk.", "Maya Chen"),
            ("Human Resources", "Employee lifecycle, policies, and training.", "Samuel Okafor"),
            ("Engineering", "Product systems, infrastructure, and internal tooling.", "Amina Diallo"),
            ("Legal", "Contracts, compliance, and sensitive investigations.", "Julia Moreno"),
        ]
        created_departments = []
        for name, description, manager in departments:
            dept, _ = Department.objects.get_or_create(name=name, defaults={"description": description, "manager_name": manager})
            created_departments.append(dept)

        for index, dept in enumerate(created_departments, start=1):
            Employee.objects.get_or_create(
                matricule=f"FAE-00{index}",
                defaults={
                    "first_name": ["Alex", "Nadia", "Victor", "Sarah"][index - 1],
                    "last_name": ["Rivera", "Mbarga", "Stone", "Nkem"][index - 1],
                    "email": f"employee{index}@smartaccess.local",
                    "phone": "+237 600 000 00{index}",
                    "position": "Security Analyst",
                    "department": dept,
                    "status": Employee.ACTIVE,
                },
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready. Admin login: admin / admin12345"))
