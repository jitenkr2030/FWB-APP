"""Admin registrations for v2 gap-closing models (registered centrally in plus)."""
from django.contrib import admin

from accounts.models import ContactBlock, CountryConfig, PhotoShareGrant, ProfileEditHistory
from adminpanel.models import CMSContent
from billing.models import RefundRequest
from growth.models import Promotion

admin.site.register(ProfileEditHistory)
admin.site.register(ContactBlock)
admin.site.register(PhotoShareGrant)
admin.site.register(CountryConfig)
admin.site.register(CMSContent)
admin.site.register(Promotion)
admin.site.register(RefundRequest)
