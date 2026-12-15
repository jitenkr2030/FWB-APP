"""Django admin registrations for the discovery app (Module 06/07)."""
from django.contrib import admin

from discovery.models import Boost, DiscoveryImpression, Like, Match, Pass

admin.site.register(Like)
admin.site.register(Pass)
admin.site.register(Match)
admin.site.register(DiscoveryImpression)
admin.site.register(Boost)
