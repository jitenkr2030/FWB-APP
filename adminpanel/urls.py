"""URLs for the admin panel (Module 15)."""
from django.urls import path

from . import views

app_name = "adminpanel"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("users/", views.users, name="users"),
    path("verifications/", views.verifications, name="verifications"),
    path("reports/", views.reports, name="reports"),
    path("billing/", views.billing_admin, name="billing"),
    path("audit/", views.audit_log, name="audit"),
]
