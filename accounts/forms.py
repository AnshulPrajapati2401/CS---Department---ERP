"""Authentication and profile forms for CS Department ERP."""

from django import forms
from django.core.exceptions import ValidationError

from accounts.models import CustomUser

MAX_PROFILE_PIC_BYTES = 2 * 1024 * 1024  # 2 MB


class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email address"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Password"})
    )
    remember_me = forms.BooleanField(required=False)

    def clean_email(self) -> str:
        return self.cleaned_data["email"].strip().lower()


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "gender", "address", "profile_pic"]

    def clean_profile_pic(self):
        pic = self.cleaned_data.get("profile_pic")
        if pic and hasattr(pic, "size") and pic.size > MAX_PROFILE_PIC_BYTES:
            raise ValidationError("Profile picture must be 2 MB or smaller.")
        return pic
