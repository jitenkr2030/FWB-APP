"""
Growth app — Module 16 (Referral & Growth System).

Rewards never depend on recruiting people into intimate activity or pressuring
others to join.
"""
from django.db import models


class Referral(models.Model):
    """A member invites another adult using their referral code (Module 16)."""
    referrer = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="referrals_made")
    referred = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="referred_by")
    code_used = models.CharField(max_length=12)
    reward_credits = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.referrer} -> {self.referred}"


class PromoCampaign(models.Model):
    """Promotional campaigns, welcome offers, app-install attribution (Mod 16)."""
    name = models.CharField(max_length=80)
    code = models.CharField(max_length=24, unique=True)
    description = models.TextField(blank=True)
    reward_credits = models.PositiveIntegerField(default=0)
    starts_at = models.DateField()
    ends_at = models.DateField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class ReferralAbuseFlag(models.Model):
    """Referral abuse detection (Module 16)."""
    referral = models.ForeignKey(Referral, on_delete=models.CASCADE, related_name="abuse_flags")
    reason = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)


class Promotion(models.Model):
    """Promotion management — coupons, offers, campaigns (Module 15/16)."""
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=24, unique=True)
    kind = models.CharField(max_length=24, choices=[
        ("discount", "Discount"), ("credits", "Referral credits"),
        ("free_trial", "Free trial"), ("spotlight", "Spotlight")])
    value = models.PositiveIntegerField(default=0)
    starts_at = models.DateField()
    ends_at = models.DateField()
    is_active = models.BooleanField(default=True)
    country = models.CharField(max_length=2, blank=True)

    def __str__(self):
        return self.name
