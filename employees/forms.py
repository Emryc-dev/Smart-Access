from django import forms

from .models import Employee


class EmployeeForm(forms.ModelForm):
    face_capture = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = Employee
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "matricule",
            "position",
            "department",
            "photo",
            "status",
        ]

    def save(self, commit=True):
        employee = super().save(commit=False)
        if commit:
            employee.save()
            self.save_m2m()
        return employee
