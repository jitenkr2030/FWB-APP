"""Django admin registrations for the support app (Module 14)."""
from django.contrib import admin

from support.models import HelpArticle, LegalDocument, SafetyResource, SupportTicket, TicketMessage

admin.site.register(HelpArticle)
admin.site.register(SafetyResource)
admin.site.register(LegalDocument)
admin.site.register(SupportTicket)
admin.site.register(TicketMessage)
