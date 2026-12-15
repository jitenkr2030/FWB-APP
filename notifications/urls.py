"""URLs for notifications (Module 12)."""
from django.urls import path

from . import views

app_name = "notifications"

urlpatterns = [
    path("", views.notification_list, name="list"),
    path("<int:note_id>/read/", views.mark_read, name="mark_read"),
    path("all-read/", views.mark_all_read, name="mark_all_read"),
    path("settings/", views.notification_settings, name="settings"),
]
