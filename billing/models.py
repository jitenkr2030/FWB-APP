"""
Billing app — Module 11 (Premium Membership & Payments).

Freemium model: the free experience stays useful; paid benefits improve
convenience and personalization, never control over other members.

NON-NEGOTIABLE monetization rules:
  * No paid access to unmatched users' inboxes.
  * No purchase of consent.
  * No guaranteed matches.
  * No paid bypass of blocks or safety restrictions.
"""
from django.conf import settings
from django.db import models


class Plan(models.TextChoices):
    FREE = "FREE", "INTIMLY Free"
    PLUS = "PLUS", "INTIMLY Plus"
    PREMIUM = "PREMIUM", "INTIMLY Premium"
    ELITE = "ELITE", "INTIMLY Elite"


class Subscription(models.TextChoices):
    pass


class MemberSubscription(models.Model):
    """A member's current subscription tier (Module 11)."""
    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="subscription")
    tier = models.CharField(max_length=12, choices=Plan.choices, default=Plan.FREE)
    status = models.CharField(max_length=12, choices=[
        ("active", "Active"), ("expired", "Expired"),
        ("cancelled", "Cancelled"), ("past_due", "Past due"),
    ], default="active")
    started_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    auto_renew = models.BooleanField(default=False)
    monthly_amount = models.PositiveIntegerField(default=0)
    currency = models.CharField(max_length=3, default=settings.INTIMLY_DEFAULT_CURRENCY)

    def __str__(self):
        return f"{self.user} – {self.tier}"

    @property
    def is_paid(self):
        return self.tier != Plan.FREE

    @property
    def daily_discovery(self):
        return settings.INTIMLY_PLANS.get(self.tier, settings.INTIMLY_PLANS["FREE"])["discovery_daily"]


class Transaction(models.Model):
    """A billing transaction: subscription, boost, refund (Module 11)."""
    class Type(models.TextChoices):
        SUBSCRIPTION = "subscription", "Subscription"
        BOOST = "boost", "Boost / spotlight"
        DISCOVERY_PACK = "pack", "Discovery pack"
        REFUND = "refund", "Refund"
        REFERRAL_CREDIT = "referral", "Referral credit"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="transactions")
    txn_type = models.CharField(max_length=16, choices=Type.choices)
    amount = models.PositiveIntegerField(default=0)
    currency = models.CharField(max_length=3, default=settings.INTIMLY_DEFAULT_CURRENCY)
    status = models.CharField(max_length=12, choices=[
        ("pending", "Pending"), ("success", "Success"),
        ("failed", "Failed"), ("refunded", "Refunded"),
    ], default="pending")
    gateway_ref = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Invoice(models.Model):
    """Billing history & invoices (Module 11)."""
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE, related_name="invoice")
    invoice_number = models.CharField(max_length=40, unique=True)
    pdf_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Coupon(models.Model):
    """Promotional coupons (Module 11)."""
    code = models.CharField(max_length=24, unique=True)
    discount_percent = models.PositiveIntegerField(default=0)
    max_uses = models.PositiveIntegerField(default=100)
    uses = models.PositiveIntegerField(default=0)
    valid_from = models.DateField()
    valid_to = models.DateField()
    is_active = models.BooleanField(default=True)


class RefundRequest(models.Model):
    """Cancellation and refund management (Module 11)."""
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        PROCESSED = "processed", "Processed"

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="refund_requests")
    transaction = models.ForeignKey(Transaction, on_delete=models.SET_NULL, null=True, blank=True)
    reason = models.TextField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.REQUESTED)
    requested_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-requested_at"]
