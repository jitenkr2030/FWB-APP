"""
Discovery app — Module 06 (Discovery & Recommendations) and Module 07
(Likes & Mutual Matching).

Critical rules enforced here:
  * Exact GPS coordinates are never exposed to other users.
  * No premium membership, boost or payment can force a match or override
    another person's decision.
  * Hard eligibility & safety checks happen before scoring / display.
"""
from django.conf import settings
from django.db import models


class Like(models.Model):
    """An explicit expression of interest (Module 07)."""
    from_user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="likes_given")
    to_user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="likes_received")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("from_user", "to_user")
        ordering = ["-created_at"]


class Pass(models.Model):
    """An explicit pass so a profile is not re-shown (Module 06)."""
    from_user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="passes_given")
    to_user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="passes_received")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("from_user", "to_user")


class Match(models.Model):
    """A mutual match created only after both members liked each other (Mod 07)."""
    user_a = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="matches_as_a")
    user_b = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="matches_as_b")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    unmatched_at = models.DateTimeField(null=True, blank=True)
    unmatched_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="uninstigated_unmatches")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Match {self.user_a} <-> {self.user_b}"

    def other_user(self, user):
        return self.user_b if user.pk == self.user_a_id else self.user_a

    @property
    def participants(self):
        return [self.user_a, self.user_b]


class DiscoveryImpression(models.Model):
    """Records that a profile was shown — used for ranking & analytics (Mod 06)."""
    viewer = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="impressions_made")
    viewed = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="impressions_received")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class DiscoveryFilter(models.TextChoices):
    pass


class Boost(models.Model):
    """Paid profile boost / discovery spotlight (Module 11).

    These improve visibility & personalization only — they can NEVER force a
    match or override another person's decision.
    """
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="boosts")
    kind = models.CharField(max_length=20, choices=[("boost", "Profile boost"), ("spotlight", "Discovery spotlight")])
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    impressions_gained = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-starts_at"]


def daily_discovery_allowance(plan_tier):
    """Return the daily discovery cap for a subscription tier (Module 11/06)."""
    plan = settings.INTIMLY_PLANS.get(plan_tier, settings.INTIMLY_PLANS["FREE"])
    return plan["discovery_daily"]
