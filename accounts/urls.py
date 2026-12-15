"""URLs for the accounts app (Module 01, 04, 09)."""
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("", views.landing, name="landing"),
    path("register/", views.register, name="register"),
    path("verify-otp/", views.verify_otp, name="verify_otp"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("verify-status/", views.verify_status, name="verify_status"),
    path("profile/basics/", views.profile_basics, name="profile_basics"),
    path("profile/", views.my_profile, name="my_profile"),
    path("profile/photos/", views.my_photos, name="my_photos"),
    path("profile/prompts/", views.my_prompts, name="my_prompts"),
    path("privacy/", views.privacy_settings, name="privacy_settings"),
    path("account/", views.account_lifecycle, name="account_lifecycle"),
    path("account/export/", views.data_export, name="data_export"),
    path("u/<int:user_id>/", views.public_profile, name="public_profile"),
]
