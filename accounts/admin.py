"""Django admin registrations for the accounts app (Module 01/04/09)."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from accounts.models import (
    DeviceSession, LoginEvent, Profile, ProfilePhoto, ProfilePrompt,
    ProfilePromptAnswer, User, VerificationRecord,
)


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("email", "phone", "display_age", "verification_level", "account_status", "is_age_assured")
    list_filter = ("verification_level", "account_status", "is_age_assured", "is_staff")
    search_fields = ("email", "phone", "referral_code")
    ordering = ("-date_joined",)
    fieldsets = (
        (None, {"fields": ("email", "phone", "password")}),
        ("Identity & age", {"fields": ("date_of_birth", "date_of_birth_verified", "is_age_assured", "policies_accepted_at")}),
        ("Verification & status", {"fields": ("verification_level", "account_status", "two_factor_enabled")}),
        ("Social sign-in", {"fields": ("google_sub", "apple_sub")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Other", {"fields": ("referral_code", "last_login_ip")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email", "phone", "date_of_birth", "password1", "password2")}),)


admin.site.register(Profile)
admin.site.register(ProfilePhoto)
admin.site.register(ProfilePrompt)
admin.site.register(ProfilePromptAnswer)
admin.site.register(VerificationRecord)
admin.site.register(DeviceSession)
admin.site.register(LoginEvent)
