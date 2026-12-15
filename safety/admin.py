"""Django admin registrations for the safety app (Module 10)."""
from django.contrib import admin

from safety.models import (
    Block, ModerationAppeal, ModerationCase, Report, SafetyCheckIn, TrustedContact,
)

admin.site.register(Block)
admin.site.register(Report)
admin.site.register(ModerationCase)
admin.site.register(ModerationAppeal)
admin.site.register(SafetyCheckIn)
admin.site.register(TrustedContact)
