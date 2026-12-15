"""URLs for billing & payments (Module 11)."""
from django.urls import path

from . import views

app_name = "billing"

urlpatterns = [
    path("", views.plans, name="plans"),
    path("subscribe/<str:tier>/", views.subscribe, name="subscribe"),
    path("cancel/", views.cancel, name="cancel"),
    path("boost/", views.boost, name="boost"),
    path("transactions/", views.transactions, name="transactions"),
]
