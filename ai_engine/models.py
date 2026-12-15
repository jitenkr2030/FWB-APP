"""
AI engine app — Module 13 (AI & Smart Recommendations).

AI improves safety and compatibility rather than making sensitive personal
decisions automatically. A compatibility score is ONLY a recommendation signal;
it must never predict attraction, sexual compatibility or consent.

Compatibility model:
    S = 0.35*I + 0.25*P + 0.20*H + 0.10*L + 0.10*A
  I = FWB intention compatibility
  P = Preference compatibility
  H = Shared interests
  L = Language compatibility
  A = Availability & communication compatibility

Hard eligibility and safety checks happen BEFORE scoring.
"""
from django.conf import settings
from django.db import models


class CompatibilityScore(models.Model):
    """Cached compatibility score between two members (Module 13)."""
    user_a = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="+")
    user_b = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="+")
    score = models.FloatField(default=0.0)
    intention = models.FloatField(default=0.0)
    preferences = models.FloatField(default=0.0)
    interests = models.FloatField(default=0.0)
    language = models.FloatField(default=0.0)
    availability = models.FloatField(default=0.0)
    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user_a", "user_b")
        ordering = ["-score"]

    def __str__(self):
        return f"Compat {self.user_a} / {self.user_b} = {self.score:.2f}"


class FraudSignal(models.Model):
    """Fake profile / duplicate / scam signals (Module 13)."""
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="fraud_signals")
    signal_type = models.CharField(max_length=24, choices=[
        ("fake_profile", "Fake profile"),
        ("duplicate_account", "Duplicate account"),
        ("scam_pattern", "Scam pattern"),
        ("spam_pattern", "Spam pattern"),
    ])
    risk_level = models.CharField(max_length=12, choices=[
        ("low", "Low"), ("medium", "Medium"), ("high", "High"),
    ], default="low")
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ModerationFlag(models.Model):
    """Automated image / text moderation flags queued for human review (Mod 13)."""
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="moderation_flags")
    flag_type = models.CharField(max_length=24, choices=[
        ("image", "Image moderation"),
        ("text", "Text moderation"),
        ("harassment", "Harassment"),
        ("prohibited_imagery", "Prohibited imagery"),
    ])
    severity = models.CharField(max_length=12, default="medium")
    target_id = models.PositiveIntegerField(null=True, blank=True)
    reviewed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


# --- Helpers exposed for the discovery ranking pipeline --------------------

def weighted_score(components):
    """Apply the INTIMLY compatibility weights to component scores in [0,1]."""
    w = settings.INTIMLY_COMPAT_WEIGHTS
    return round(
        w["intention"] * components["intention"]
        + w["preferences"] * components["preferences"]
        + w["interests"] * components["interests"]
        + w["language"] * components["language"]
        + w["availability"] * components["availability"],
        4,
    )
