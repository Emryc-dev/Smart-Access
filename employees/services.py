import re

from django.utils import timezone

from .models import Employee


def department_code(department):
    words = re.findall(r"[A-Za-z0-9]+", department.name.upper())
    if not words:
        return "GEN"
    if len(words) == 1:
        return words[0][:3].ljust(2, "X")
    return "".join(word[0] for word in words)[:4]


def generate_employee_matricule(employee):
    year = timezone.now().year
    code = department_code(employee.department)
    prefix = f"SA-{code}-{year}-"
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    highest_sequence = 0

    existing_matricules = Employee.objects.filter(matricule__startswith=prefix).values_list("matricule", flat=True)
    for matricule in existing_matricules:
        match = pattern.match(matricule)
        if match:
            highest_sequence = max(highest_sequence, int(match.group(1)))

    next_sequence = highest_sequence + 1
    while True:
        matricule = f"{prefix}{next_sequence:04d}"
        if not Employee.objects.filter(matricule=matricule).exists():
            return matricule
        next_sequence += 1
