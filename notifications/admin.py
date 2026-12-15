"""Django admin registrations for the notifications app (Module 12)."""
from django.contrib import admin

from notifications.models import Notification, NotificationPreference

admin.site.register(Notification)
admin.site.register(NotificationPreference)
