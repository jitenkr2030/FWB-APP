"""URLs for user support & help centre (Module 14)."""
from django.urls import path

from . import views

app_name = "support"

urlpatterns = [
    path("", views.help_centre, name="help_centre"),
    path("article/<slug:slug>/", views.article, name="article"),
    path("safety/", views.safety_resources, name="safety_resources"),
    path("tickets/", views.ticket_list, name="tickets"),
    path("tickets/new/", views.ticket_new, name="ticket_new"),
    path("tickets/<int:ticket_id>/", views.ticket_detail, name="ticket_detail"),
]
