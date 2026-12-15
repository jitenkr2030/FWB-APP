"""Shared helpers used across INTIMLY apps."""
import datetime

from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone

from accounts.models import User
from discovery.models import Like, Pass, DiscoveryImpression, daily_discovery_allowance
from safety.models import Block


def get_client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def is_verified_adult(user):
    """Module 01 gate: unverified users must not get unrestricted access."""
    if not user or not user.is_authenticated:
        return False
    return getattr(user, "has_unrestricted_access", False)


verified_adult_required = user_passes_test(
    is_verified_adult,
    login_url="accounts:verify_status",
)


def daily_discovery_used(user):
    """How many profiles the member has already seen today (Module 06)."""
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return DiscoveryImpression.objects.filter(
        viewer=user, created_at__gte=today_start).count()


def daily_discovery_remaining(user):
    tier = getattr(getattr(user, "subscription", None), "tier", "FREE")
    allowance = daily_discovery_allowance(tier)
    return max(0, allowance - daily_discovery_used(user))


def discoverable_queryset(viewer):
    """Return User queryset eligible to be shown to `viewer`.

    Applies age, safety, visibility and preference filters and excludes blocked,
    suspended and already-dismissed profiles (Module 06 functions).
    Exact GPS is never exposed.
    """
    qs = User.objects.filter(account_status=User.AccountStatus.ACTIVE).exclude(pk=viewer.pk)
    # Exclude self, blocked either way, already liked/passed.
    blocked_ids = set(Block.objects.filter(blocker=viewer).values_list("blocked_id", flat=True))
    blocked_ids |= set(Block.objects.filter(blocked=viewer).values_list("blocker_id", flat=True))
    liked_ids = set(Like.objects.filter(from_user=viewer).values_list("to_user_id", flat=True))
    passed_ids = set(Pass.objects.filter(from_user=viewer).values_list("to_user_id", flat=True))
    seen_ids = liked_ids | passed_ids | blocked_ids
    qs = qs.exclude(pk__in=seen_ids)
    # Exclude hidden / paused profiles.
    qs = qs.exclude(_profile__is_hidden=True)
    # Exclude non-verified-adults (unverified users don't get discovery).
    qs = qs.filter(is_age_assured=True).exclude(verification_level=User.VerificationLevel.NONE)
    return qs.select_related("_profile")


def age_within_range(member, prefs):
    age = member.display_age
    if age is None:
        return False
    return prefs.preferred_age_min <= age <= prefs.preferred_age_max


def split_csv(value):
    return {t.strip().lower() for t in (value or "").split(",") if t.strip()}


def match_q(u1, u2):
    """Q expression matching the active match between two users (either order)."""
    from django.db.models import Q
    return Q(user_a=u1, user_b=u2) | Q(user_a=u2, user_b=u1)
