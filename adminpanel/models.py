"""
Admin panel app — Module 15 (Admin & Business Management).

Private messages, intimate images and identity documents are NOT freely
accessible to administrators. Access is limited to authorized safety/legal
purposes, with logging and review (see AuditLog).
"""
from django.db import models


class AdminRole(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Admin"
    OPS_ADMIN = "ops", "Operations Admin"
    TRUST_SAFETY = "ts", "Trust & Safety Admin"
    VERIFICATION = "verification", "Verification Admin"
    SUPPORT_AGENT = "support", "Customer Support Agent"
    FINANCE = "finance", "Finance Admin"
    MARKETING = "marketing", "Marketing Admin"
    DATA_ANALYST = "analyst", "Data Analyst"


class AdminProfile(models.Model):
    """Role assignment for staff users (Module 15)."""
    user = models.OneToOneField("accounts.User", on_delete=models.CASCADE, related_name="admin_profile")
    role = models.CharField(max_length=16, choices=AdminRole.choices)
    can_access_messages = models.BooleanField(default=False)
    can_access_documents = models.BooleanField(default=False)
    can_issue_refunds = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user} – {self.get_role_display()}"


class AuditLog(models.Model):
    """Track sensitive admin actions (Module 15)."""
    actor = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, related_name="audit_actions")
    action = models.CharField(max_length=80)
    target_user = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class CMSContent(models.Model):
    """CMS — banners, help-page snippets, announcements (Module 15)."""
    class Kind(models.TextChoices):
        BANNER = "banner", "Banner"
        ANNOUNCEMENT = "announcement", "Announcement"
        HELP_SNIPPET = "help", "Help snippet"

    kind = models.CharField(max_length=16, choices=Kind.choices)
    title = models.CharField(max_length=120)
    body = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    country = models.CharField(max_length=2, blank=True, help_text="Empty = all markets")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
