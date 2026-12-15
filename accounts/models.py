"""
Accounts app — Module 01 (Authentication & Account Security), Module 04
(User Profile Management) and Module 09 (Privacy & Visibility Controls).

This app owns the verified-adult identity that the rest of INTIMLY depends on.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.conf import settings


class User(AbstractUser):
    """A verified adult member of INTIMLY.

    Username is unused; members authenticate with email or phone. Every member
    must pass an 18+ age gate before gaining discovery or messaging access.
    """

    class VerificationLevel(models.TextChoices):
        NONE = "none", "Unverified"
        BASIC = "basic", "Mobile/Email verified"
        SELFIE = "selfie", "Selfie + liveness verified"
        IDENTITY = "identity", "Identity document verified"

    class AccountStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused by user"
        SUSPENDED = "suspended", "Suspended"
        BANNED = "banned", "Banned"
        DELETED = "deleted", "Deleted"

    # Remove the username-based flow; we use email/phone.
    username = None
    first_name = None
    last_name = None

    email = models.EmailField(unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    date_of_birth_verified = models.BooleanField(default=False)

    # Google / Apple social sign-in linkage.
    google_sub = models.CharField(max_length=128, unique=True, null=True, blank=True)
    apple_sub = models.CharField(max_length=128, unique=True, null=True, blank=True)

    verification_level = models.CharField(
        max_length=16, choices=VerificationLevel.choices,
        default=VerificationLevel.NONE,
    )
    account_status = models.CharField(
        max_length=16, choices=AccountStatus.choices,
        default=AccountStatus.ACTIVE,
    )

    two_factor_enabled = models.BooleanField(default=False)
    is_age_assured = models.BooleanField(default=False)
    policies_accepted_at = models.DateTimeField(null=True, blank=True)

    # Self-managed referral code (also used by the growth app).
    referral_code = models.CharField(max_length=12, unique=True, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["date_of_birth"]

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return self.email or self.phone or f"User#{self.pk}"

    @property
    def display_age(self):
        """Verified age shown on the profile without exposing date of birth."""
        if not self.date_of_birth:
            return None
        today = timezone.localdate()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    @property
    def is_adult(self):
        if not self.date_of_birth:
            return False
        return self.display_age is not None and self.display_age >= settings.INTIMLY_MIN_AGE

    @property
    def is_verified_adult(self):
        """Unrestricted discovery/messaging requires age assurance + basic verification."""
        return self.is_age_assured and self.verification_level != self.VerificationLevel.NONE

    @property
    def has_unrestricted_access(self):
        """Unverified users must not receive unrestricted discovery or messaging."""
        if self.account_status != self.AccountStatus.ACTIVE:
            return False
        return self.is_verified_adult

    @property
    def profile(self):
        try:
            return self._profile
        except Profile.DoesNotExist:
            return Profile.objects.create(user=self)


class Profile(models.Model):
    """Public-facing profile identity. Module 04."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="_profile")

    display_name = models.CharField(max_length=60)
    gender_identity = models.CharField(max_length=60, blank=True)
    pronouns = models.CharField(max_length=40, blank=True)
    sexual_orientation = models.CharField(max_length=60, blank=True)
    city = models.CharField(max_length=80, blank=True)
    country = models.CharField(max_length=2, default=settings.INTIMLY_MARKET_COUNTRY)
    languages = models.CharField(max_length=200, blank=True, help_text="Comma separated")
    occupation = models.CharField(max_length=80, blank=True)
    education = models.CharField(max_length=80, blank=True)
    interests = models.CharField(max_length=300, blank=True, help_text="Comma separated")
    lifestyle = models.CharField(max_length=300, blank=True)
    about_me = models.TextField(blank=True)
    video = models.FileField(upload_to="profile_video/", null=True, blank=True,
                             help_text="Profile video, subject to moderation and store policies.")

    # Privacy / visibility controls (Module 09).
    is_incognito = models.BooleanField(default=False)
    is_hidden = models.BooleanField(default=False)
    hide_online_status = models.BooleanField(default=False)
    hide_last_active = models.BooleanField(default=False)
    hide_read_receipts = models.BooleanField(default=False)
    approximate_location_only = models.BooleanField(default=True)

    # Approximate coordinates used only for distance ranking — never exposed.
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)

    last_active_at = models.DateTimeField(null=True, blank=True)
    profile_completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.display_name} ({self.user.display_age}y)"

    @property
    def photo_count(self):
        return self.photos.count()

    @property
    def completeness_pct(self):
        """Profile completeness indicator (Module 04)."""
        fields = [
            self.display_name, self.gender_identity, self.city, self.languages,
            self.interests, self.about_me, self.occupation,
        ]
        filled = sum(1 for f in fields if f)
        photo_bonus = 1 if self.photos.filter(is_private=False).exists() else 0
        total = len(fields) + 1
        return int(((filled + photo_bonus) / total) * 100)

    @property
    def public_photos(self):
        return self.photos.filter(is_private=False, is_approved=True).order_by("order")


class ProfilePhoto(models.Model):
    """Profile photographs with moderation and selective sharing (Module 04)."""

    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="profile_photos/")
    order = models.PositiveIntegerField(default=0)
    is_private = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    caption = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "created_at"]

    def __str__(self):
        tag = "private" if self.is_private else "public"
        return f"Photo#{self.pk} ({tag})"


class ProfilePrompt(models.Model):
    """Icebreaker prompts members can answer on their profile (Module 04)."""
    text = models.CharField(max_length=160, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.text


class ProfilePromptAnswer(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="prompt_answers")
    prompt = models.ForeignKey(ProfilePrompt, on_delete=models.CASCADE)
    answer = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("profile", "prompt")


class VerificationRecord(models.Model):
    """Module 10 verification system — tracks each verification attempt."""

    class VerificationType(models.TextChoices):
        MOBILE = "mobile", "Mobile OTP"
        EMAIL = "email", "Email link"
        SELFIE = "selfie", "Selfie photo"
        LIVENESS = "liveness", "Liveness check"
        IDENTITY = "identity", "Identity document"
        PHOTO = "photo", "Profile photo match"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="verifications")
    verification_type = models.CharField(max_length=16, choices=VerificationType.choices)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="reviewed_verifications", limit_choices_to={"is_staff": True},
    )
    notes = models.TextField(blank=True)
    reference_image = models.ImageField(upload_to="verification/", null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.user} - {self.verification_type} ({self.status})"


class DeviceSession(models.Model):
    """Module 01 device & session management + suspicious login detection."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    device_label = models.CharField(max_length=120)
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=255, blank=True)
    last_seen = models.DateTimeField(auto_now=True)
    is_suspicious = models.BooleanField(default=False)
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ["-last_seen"]


class LoginEvent(models.Model):
    """Audit trail for suspicious-login detection (Module 01)."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="login_events")
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=255, blank=True)
    success = models.BooleanField(default=False)
    flagged = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ProfileEditHistory(models.Model):
    """Profile edit history for moderation purposes (Module 04)."""
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="edit_history")
    field_name = models.CharField(max_length=60)
    old_value = models.TextField(blank=True)
    new_value = models.TextField(blank=True)
    edited_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-edited_at"]


class ContactBlock(models.Model):
    """Block phone contacts from discovery (Module 09).

    Members upload/sync contact phone numbers so people they already know are
    suppressed from their discovery feed.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="blocked_contacts")
    phone = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "phone")


class PhotoShareGrant(models.Model):
    """Selective photo sharing (Module 04/09) — grant a matched member access
    to a specific private photo."""
    photo = models.ForeignKey(ProfilePhoto, on_delete=models.CASCADE, related_name="grants")
    granted_to = models.ForeignKey(User, on_delete=models.CASCADE, related_name="photo_grants")
    granted_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("photo", "granted_to")


class CountryConfig(models.Model):
    """Internationalization config (Module 17) — per-country market settings.

    Additional countries are enabled through configuration rather than
    rebuilding the platform.
    """
    code = models.CharField(max_length=2, unique=True)
    name = models.CharField(max_length=80)
    currency = models.CharField(max_length=3)
    min_age = models.PositiveIntegerField(default=18)
    price_plus = models.PositiveIntegerField(default=199)
    price_premium = models.PositiveIntegerField(default=399)
    price_elite = models.PositiveIntegerField(default=799)
    is_enabled = models.BooleanField(default=False)
    default_language = models.CharField(max_length=8, default="en")

    def __str__(self):
        return f"{self.code} — {self.name}"
