"""Django admin registrations for the admin panel app (Module 15)."""
from django.contrib import admin

from adminpanel.models import AdminProfile, AuditLog

admin.site.register(AdminProfile)
admin.site.register(AuditLog)
