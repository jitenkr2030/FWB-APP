"""
Support app — Module 14 (User Support & Help Centre) + Module 17
internationalization scaffolding.

Includes FAQs, help centre, support tickets, verification & subscription
assistance, refund requests, appeal submission, safety resource information,
community standards, terms, privacy policy, and consent & safety education.
"""
from django.db import models


class HelpArticle(models.Model):
    """FAQ & help-centre articles (Module 14)."""
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=40, default="General")
    body = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class SupportTicket(models.Model):
    """In-app support tickets (Module 14)."""
    class Topic(models.TextChoices):
        ACCOUNT = "account", "Account recovery"
        VERIFICATION = "verification", "Verification assistance"
        SUBSCRIPTION = "subscription", "Subscription assistance"
        REFUND = "refund", "Refund request"
        REPORT_STATUS = "report", "Report status"
        PRIVACY = "privacy", "Privacy / data request"
        APPEAL = "appeal", "Appeal submission"
        OTHER = "other", "Other"

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="support_tickets")
    subject = models.CharField(max_length=160)
    topic = models.CharField(max_length=16, choices=Topic.choices, default=Topic.OTHER)
    status = models.CharField(max_length=12, choices=[
        ("open", "Open"), ("in_progress", "In progress"),
        ("resolved", "Resolved"), ("closed", "Closed"),
    ], default="open")
    assigned_to = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="assigned_tickets", limit_choices_to={"is_staff": True})
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]


class TicketMessage(models.Model):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]


class SafetyResource(models.Model):
    """Emergency resource information & consent/safety education (Module 14)."""
    title = models.CharField(max_length=160)
    body = models.TextField()
    contact = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=2, default="IN")
    is_emergency = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class LegalDocument(models.Model):
    """Terms of service, privacy policy, community standards (Module 14/17)."""
    class Kind(models.TextChoices):
        TERMS = "terms", "Terms of service"
        PRIVACY = "privacy", "Privacy policy"
        COMMUNITY = "community", "Community standards"
        CONSENT_EDU = "consent", "Consent & safety education"

    kind = models.CharField(max_length=16, choices=Kind.choices)
    version = models.CharField(max_length=20)
    body = models.TextField()
    effective_from = models.DateField()
    country = models.CharField(max_length=2, default="IN")
    language = models.CharField(max_length=8, default="en")

    class Meta:
        ordering = ["-effective_from"]
