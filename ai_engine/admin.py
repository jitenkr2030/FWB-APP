"""Django admin registrations for the AI engine app (Module 13)."""
from django.contrib import admin

from ai_engine.models import CompatibilityScore, FraudSignal, ModerationFlag

admin.site.register(CompatibilityScore)
admin.site.register(FraudSignal)
admin.site.register(ModerationFlag)
