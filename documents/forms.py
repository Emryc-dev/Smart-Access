from django import forms

from .models import CompanyDocument


ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".png", ".jpg", ".jpeg"}


class CompanyDocumentForm(forms.ModelForm):
    class Meta:
        model = CompanyDocument
        fields = ["title", "description", "file", "department", "confidentiality_level", "is_active"]

    def clean_file(self):
        file = self.cleaned_data["file"]
        ext = "." + file.name.rsplit(".", 1)[-1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError("Unsupported file type for company documents.")
        if file.size > 20 * 1024 * 1024:
            raise forms.ValidationError("Document must be smaller than 20 MB.")
        return file
