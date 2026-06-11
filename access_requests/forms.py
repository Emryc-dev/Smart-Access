from django import forms

from .models import AccessRequest


class AccessRequestForm(forms.ModelForm):
    class Meta:
        model = AccessRequest
        fields = ["reason"]
        widgets = {"reason": forms.Textarea(attrs={"rows": 5})}


class AccessReviewForm(forms.ModelForm):
    class Meta:
        model = AccessRequest
        fields = ["admin_comment", "access_expires_at"]
        widgets = {"access_expires_at": forms.DateTimeInput(attrs={"type": "datetime-local"})}
