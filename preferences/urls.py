"""URLs for the preferences app (Module 05)."""
from django.urls import path

from . import views

app_name = "preferences"

urlpatterns = [
    path("", views.preferences_edit, name="edit"),
    path("boundaries/", views.boundaries_edit, name="boundaries"),
    path("questionnaire/", views.questionnaire_edit, name="questionnaire"),
]
