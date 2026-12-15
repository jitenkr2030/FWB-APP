"""URLs for referral & growth (Module 16)."""
from django.urls import path

from . import views

app_name = "growth"

urlpatterns = [
    path("", views.referral_page, name="referral"),
]
