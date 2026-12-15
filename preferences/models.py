"""
Preferences app — Module 05 (FWB Preferences & Relationship Expectations).

One of INTIMLY's most important modules: helps two adults understand whether
their expectations align *before* matching. These are editable compatibility
attributes, NOT relationship categories. The only relationship category on
INTIMLY is Friends with Benefits.
"""
from django.conf import settings
from django.db import models


class FWBPreference(models.Model):
    """Compatibility preferences each member sets (Module 05).

    Gender, orientation, interests, preferences and boundaries are compatibility
    attributes, never separate relationship categories.
    """
    user = models.OneToOneField(
        "accounts.User", on_delete=models.CASCADE, related_name="fwb_preferences")

    # Preferred adult age range.
    preferred_age_min = models.PositiveIntegerField(default=settings.INTIMLY_MIN_AGE)
    preferred_age_max = models.PositiveIntegerField(default=60)

    # Preferred genders (comma separated; e.g. "woman,man,non-binary").
    preferred_genders = models.CharField(max_length=120, blank=True)
    orientation_compatibility = models.CharField(max_length=120, blank=True)

    # Preferred city and distance (km). Exact GPS is never exposed.
    preferred_city = models.CharField(max_length=80, blank=True)
    max_distance_km = models.PositiveIntegerField(default=50)
    preferred_languages = models.CharField(max_length=120, blank=True)

    # Shared interests & lifestyle compatibility.
    shared_interests = models.CharField(max_length=300, blank=True)
    lifestyle_match = models.CharField(max_length=300, blank=True)

    COMMUNICATION_CHOICES = [
        ("daily", "Daily check-ins"),
        ("few_times_week", "A few times a week"),
        ("weekly", "Weekly"),
        ("on_demand", "On demand / when we meet"),
    ]
    communication_preference = models.CharField(
        max_length=20, choices=COMMUNICATION_CHOICES, default="few_times_week")

    MEETING_CHOICES = [
        ("weekly", "Weekly"),
        ("biweekly", "Every couple of weeks"),
        ("monthly", "Monthly"),
        ("flexible", "Flexible / spontaneous"),
    ]
    meeting_preference = models.CharField(
        max_length=20, choices=MEETING_CHOICES, default="flexible")

    AVAILABILITY_CHOICES = [
        ("weekdays", "Weekdays"),
        ("weeknights", "Weeknights"),
        ("weekends", "Weekends"),
        ("flexible", "Flexible"),
    ]
    availability = models.CharField(
        max_length=20, choices=AVAILABILITY_CHOICES, default="flexible")

    EXCLUSIVITY_CHOICES = [
        ("non_exclusive", "Casual, non-exclusive"),
        ("exclusive", "Exclusive FWB"),
        ("open", "Open to discussion"),
    ]
    exclusivity_expectation = models.CharField(
        max_length=20, choices=EXCLUSIVITY_CHOICES, default="open")

    PRIVACY_CHOICES = [
        ("discreet", "Highly discreet"),
        ("balanced", "Balanced"),
        ("open", "Open"),
    ]
    privacy_expectation = models.CharField(
        max_length=20, choices=PRIVACY_CHOICES, default="balanced")

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"FWB prefs for {self.user}"


class Boundary(models.Model):
    """Boundary management (Module 05).

    Consent must always be freely given, specific and ongoing. A profile
    preference or previous agreement is NEVER automatic consent.
    """
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="boundaries")

    class Kind(models.TextChoices):
        COMFORTABLE = "comfortable", "Comfortable activities"
        UNWANTED = "unwanted", "Activities I do not want"
        COMMUNICATION = "communication", "Communication boundaries"
        PERSONAL_SPACE = "personal_space", "Personal space preferences"
        PUBLIC_MEETING = "public_meeting", "Public meeting preferences"
        MEDIA_SHARING = "media_sharing", "Photography & media sharing"
        CONSENT_WITHDRAWAL = "consent_withdrawal", "Changing or withdrawing consent"

    kind = models.CharField(max_length=24, choices=Kind.choices)
    description = models.CharField(max_length=240)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["kind", "created_at"]

    def __str__(self):
        return f"{self.user} – {self.get_kind_display()}"


class ExpectationQuestion(models.TextChoices):
    """FWB expectations questionnaire prompts (voluntary, editable)."""
    pass


class ExpectationAnswer(models.Model):
    """Answers to the FWB expectations questionnaire (Module 05)."""
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="expectation_answers")
    question = models.CharField(max_length=160)
    answer = models.CharField(max_length=240)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "question")

    def __str__(self):
        return f"{self.user}: {self.question[:40]}"
