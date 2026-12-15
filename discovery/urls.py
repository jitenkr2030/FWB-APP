"""URLs for discovery & matching (Module 06, 07)."""
from django.urls import path

from . import views

app_name = "discovery"

urlpatterns = [
    path("", views.feed, name="feed"),
    path("like/<int:user_id>/", views.like, name="like"),
    path("pass/<int:user_id>/", views.pass_profile, name="pass"),
    path("matches/", views.matches, name="matches"),
    path("matches/<int:match_id>/", views.match_detail, name="match_detail"),
    path("matches/<int:match_id>/unmatch/", views.unmatch, name="unmatch"),
]
