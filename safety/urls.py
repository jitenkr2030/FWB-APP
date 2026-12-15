"""URLs for safety & moderation (Module 10)."""
from django.urls import path

from . import views

app_name = "safety"

urlpatterns = [
    path("", views.safety_centre, name="centre"),
    path("report/<int:user_id>/", views.report_user, name="report"),
    path("block/<int:user_id>/", views.block_user, name="block"),
    path("unblock/<int:user_id>/", views.unblock, name="unblock"),
    path("reports/", views.my_reports, name="my_reports"),
    path("appeal/<int:case_id>/", views.appeal, name="appeal"),
]
