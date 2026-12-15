"""
Safety app — Module 10 (Trust, Safety & User Verification) and the moderation
workflow.

Moderation workflow: user submits report -> automated risk classification ->
human trust & safety review -> action / no-violation / escalation -> user
notification and appeal process.
"""
from django.db import models


class Block(models.Model):
    """A member blocks another. Blocked profiles never appear in discovery."""
    blocker = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="blocks_made")
    blocked = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="blocks_received")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("blocker", "blocked")


class Report(models.Model):
    """A safety report against a profile, message or photograph (Module 10)."""
    class TargetType(models.TextChoices):
        PROFILE = "profile", "Profile"
        MESSAGE = "message", "Message"
        PHOTO = "photo", "Photograph"
        CALL = "call", "Call"

    class Reason(models.TextChoices):
        HARASSMENT = "harassment", "Harassment or threats"
        FAKE_PROFILE = "fake", "Fake profile / impersonation"
        DUPLICATE = "duplicate", "Duplicate account"
        SCAM = "scam", "Financial scam"
        SUSPICIOUS_LINK = "link", "Suspicious link"
        NON_CONSENSUAL = "ncii", "Non-consensual imagery"
        UNDERAGE = "underage", "Underage"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        CLASSIFIED = "classified", "Risk classified"
        IN_REVIEW = "review", "In human review"
        RESOLVED = "resolved", "Resolved"
        ESCALATED = "escalated", "Escalated"

    reporter = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True,
        related_name="reports_filed")
    reported_user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="reports_against")
    target_type = models.CharField(max_length=12, choices=TargetType.choices)
    target_id = models.PositiveIntegerField(null=True, blank=True)
    reason = models.CharField(max_length=16, choices=Reason.choices)
    detail = models.TextField(blank=True)
    risk_level = models.CharField(max_length=12, choices=[
        ("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical"),
    ], default="low")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.SUBMITTED)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Report#{self.pk} {self.reason} ({self.status})"


class ModerationCase(models.Model):
    """Human trust & safety review case linked to one or more reports (Mod 10)."""
    report = models.OneToOneField(Report, on_delete=models.CASCADE, related_name="case")
    assigned_to = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="moderation_cases", limit_choices_to={"is_staff": True})
    evidence = models.TextField(blank=True, help_text="Summary; raw intimate content is not stored here.")
    action = models.CharField(max_length=24, choices=[
        ("none", "No violation"),
        ("warning", "Warning"),
        ("content_removed", "Content removed"),
        ("temp_suspend", "Temporary suspension"),
        ("perm_ban", "Permanent ban"),
        ("authority_referral", "Referral to authorities"),
    ], blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Case#{self.pk} for Report#{self.report_id}"


class ModerationAppeal(models.Model):
    """A member appeals a moderation decision (Module 10)."""
    case = models.ForeignKey(ModerationCase, on_delete=models.CASCADE, related_name="appeals")
    appellant = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    reason = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=12, choices=[
        ("pending", "Pending"), ("upheld", "Upheld"), ("overturned", "Overturned"),
    ], default="pending")


class SafetyCheckIn(models.Model):
    """Optional scheduled safety check-in (Module 10)."""
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="safety_checkins")
    scheduled_for = models.DateTimeField()
    responded_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=12, default="pending")


class TrustedContact(models.Model):
    """Optional trusted contact (Module 10)."""
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="trusted_contacts")
    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
