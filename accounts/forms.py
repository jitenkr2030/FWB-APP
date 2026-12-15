"""Forms for the accounts app (Module 01, 04, 09)."""
import datetime

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from accounts.models import Profile, ProfilePromptAnswer, ProfilePrompt

User = get_user_model()


class RegistrationForm(forms.ModelForm):
    """Step 1: contact + mandatory 18+ age gate + policy acceptance (Module 01)."""

    password = forms.CharField(widget=forms.PasswordInput, min_length=10)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Mandatory 18+ age gate. Your date of birth stays private.",
    )
    accept_policies = forms.BooleanField(
        required=True,
        label="I am 18 or older and I accept the Terms, Privacy Policy and Community Standards.",
    )

    class Meta:
        model = User
        fields = ["email", "phone"]

    def clean_date_of_birth(self):
        dob = self.cleaned_data["date_of_birth"]
        today = datetime.date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if age < settings.INTIMLY_MIN_AGE:
            raise ValidationError(
                f"INTIMLY is strictly for adults {settings.INTIMLY_MIN_AGE}+. "
                "You are not eligible to register.")
        return dob

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password") != cleaned.get("confirm_password"):
            raise ValidationError("Passwords do not match.")
        if not cleaned.get("email") and not cleaned.get("phone"):
            raise ValidationError("Provide either an email or a mobile number.")
        return cleaned


class LoginForm(forms.Form):
    identifier = forms.CharField(label="Email or mobile number")
    password = forms.CharField(widget=forms.PasswordInput)


class OTPForm(forms.Form):
    otp = forms.CharField(
        label="One-time code",
        max_length=8,
        widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code"}),
    )


class ProfileBasicsForm(forms.ModelForm):
    """Step 3 / ongoing profile edit (Module 04)."""

    class Meta:
        model = Profile
        fields = [
            "display_name", "gender_identity", "pronouns", "sexual_orientation",
            "city", "country", "languages", "occupation", "education",
            "interests", "lifestyle", "about_me",
        ]
        widgets = {"about_me": forms.Textarea(attrs={"rows": 4})}


class PrivacySettingsForm(forms.ModelForm):
    """Module 09 privacy & visibility controls."""

    class Meta:
        model = Profile
        fields = [
            "is_incognito", "is_hidden", "hide_online_status",
            "hide_last_active", "hide_read_receipts", "approximate_location_only",
        ]


class PhotoUploadForm(forms.Form):
    image = forms.ImageField()
    is_private = forms.BooleanField(required=False)
    caption = forms.CharField(required=False, max_length=120)


class PromptAnswerForm(forms.Form):
    prompt = forms.ModelChoiceField(queryset=ProfilePrompt.objects.filter(is_active=True))
    answer = forms.CharField(max_length=300)


class SelfieVerificationForm(forms.Form):
    reference_image = forms.ImageField(label="Upload a selfie for verification")
