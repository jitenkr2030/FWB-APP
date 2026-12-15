"""URLs for messaging (Module 08)."""
from django.urls import path

from . import views

app_name = "messaging"

urlpatterns = [
    path("", views.conversation_list, name="conversation_list"),
    path("<int:match_id>/", views.conversation_detail, name="conversation"),
    path("<int:match_id>/call/", views.call_invite, name="call_invite"),
    path("<int:match_id>/mute/", views.conversation_mute, name="mute"),
    path("calls/<int:call_id>/respond/", views.call_respond, name="call_respond"),
]
