"""
Notifications app — Module 12 (Notifications & Engagement).

Marketing notifications are kept separate from essential service notifications.
SMS is reserved for essential authentication & security messages only.
"""
from django.db import models


class Notification(models.Model):
    """An in-app / push notification to a member (Module 12)."""
    class Category(models.TextChoices):
        ACCOUNT = "account", "Account / security"
        VERIFICATION = "verification", "Verification"
        DISCOVERY = "discovery", "Discovery"
        LIKE = "like", "Like"
        MATCH = "match", "Match"
        MESSAGE = "message", "Message"
        SAFETY = "safety", "Safety"
        SUBSCRIPTION = "subscription", "Subscription"
        SUPPORT = "support", "Support"
        MARKETING = "marketing", "Marketing"

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="notifications")
    category = models.CharField(max_length=16, choices=Category.choices)
    title = models.CharField(max_length=120)
    body = models.TextField(blank=True)
    link = models.CharField(max_length=200, blank=True, help_text="Deep link to a screen")
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_read(self):
        return self.read_at is not None


class NotificationPreference(models.Model):
    """Per-member notification preferences, quiet hours, marketing opt-in."""
    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="notif_prefs")
    push_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    sms_essential_only = models.BooleanField(default=True)
    marketing_opt_in = models.BooleanField(default=False)
    quiet_hours_start = models.TimeField(null=True, blank=True)
    quiet_hours_end = models.TimeField(null=True, blank=True)
    # Per-category toggles.
    push_match = models.BooleanField(default=True)
    push_message = models.BooleanField(default=True)
    push_like = models.BooleanField(default=True)
    push_safety = models.BooleanField(default=True)

    def __str__(self):
        return f"Notif prefs for {self.user}"
