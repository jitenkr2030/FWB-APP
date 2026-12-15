"""Django admin registrations for the billing app (Module 11)."""
from django.contrib import admin

from billing.models import Coupon, Invoice, MemberSubscription, Transaction

admin.site.register(MemberSubscription)
admin.site.register(Transaction)
admin.site.register(Invoice)
admin.site.register(Coupon)
