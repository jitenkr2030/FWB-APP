"""URLs for the AI engine (Module 13)."""
from django.urls import path

from . import views

app_name = "ai_engine"

urlpatterns = [
    path("insights/<int:user_id>/", views.insights, name="insights"),
    path("safety-signals/", views.safety_signals, name="safety_signals"),
]
