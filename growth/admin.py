"""Django admin registrations for the growth app (Module 16)."""
from django.contrib import admin

from growth.models import PromoCampaign, Referral, ReferralAbuseFlag

admin.site.register(Referral)
admin.site.register(PromoCampaign)
admin.site.register(ReferralAbuseFlag)
