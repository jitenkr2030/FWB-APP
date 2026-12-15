"""Django admin registrations for the messaging app (Module 08).

Note: private messages and intimate images must NOT be freely accessible to
administrators. Access here is limited and should be audit-logged in production.
"""
from django.contrib import admin

from messaging.models import CallInvitation, CallRecord, Conversation, Message, MessageReaction

admin.site.register(Conversation)
admin.site.register(Message)
admin.site.register(MessageReaction)
admin.site.register(CallInvitation)
admin.site.register(CallRecord)
