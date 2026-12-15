"""Django admin registrations for the preferences app (Module 05)."""
from django.contrib import admin

from preferences.models import Boundary, ExpectationAnswer, FWBPreference

admin.site.register(FWBPreference)
admin.site.register(Boundary)
admin.site.register(ExpectationAnswer)
