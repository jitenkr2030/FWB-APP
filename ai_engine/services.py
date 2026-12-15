"""
AI engine services — Module 13 compatibility computation & safety signals.

S = 0.35*I + 0.25*P + 0.20*H + 0.10*L + 0.10*A
  I = FWB intention compatibility
  P = Preference compatibility
  H = Shared interests
  L = Language compatibility
  A = Availability & communication compatibility

A score is ONLY a recommendation signal; it must never predict attraction,
sexual compatibility or consent. Hard eligibility & safety checks happen first.
"""
from django.db.models import Q

from accounts.models import User
from accounts.utils import match_q, split_csv
from ai_engine.models import CompatibilityScore
from ai_engine.models import weighted_score
from preferences.models import FWBPreference


def _intention_compat(a, b):
    """I: alignment on exclusivity, privacy and communication expectations."""
    try:
        pa, pb = a.fwb_preferences, b.fwb_preferences
    except FWBPreference.DoesNotExist:
        return 0.0
    score = 0.0
    if pa.exclusivity_expectation == pb.exclusivity_expectation:
        score += 0.5
    elif pa.exclusivity_expectation == "open" or pb.exclusivity_expectation == "open":
        score += 0.3  # open to discussion partially aligns
    if pa.privacy_expectation == pb.privacy_expectation:
        score += 0.3
    if pa.communication_preference == pb.communication_preference:
        score += 0.2
    return min(score, 1.0)


def _preference_compat(viewer, candidate):
    """P: does the candidate satisfy the viewer's preference filters?"""
    try:
        prefs = viewer.fwb_preferences
    except FWBPreference.DoesNotExist:
        return 0.5
    score = 0.0
    age = candidate.display_age
    if age is not None and prefs.preferred_age_min <= age <= prefs.preferred_age_max:
        score += 0.3
    cand_genders = split_csv(candidate.profile.gender_identity)
    wanted = split_csv(prefs.preferred_genders)
    if not wanted or cand_genders & wanted:
        score += 0.3
    if prefs.preferred_city and candidate.profile.city.lower() == prefs.preferred_city.lower():
        score += 0.25
    wanted_langs = split_csv(prefs.preferred_languages)
    cand_langs = split_csv(candidate.profile.languages)
    if not wanted_langs or (cand_langs & wanted_langs):
        score += 0.15
    return min(score, 1.0)


def _interests_compat(a, b):
    """H: shared interests overlap (Jaccard)."""
    ai = split_csv(a.profile.interests)
    bi = split_csv(b.profile.interests)
    if not ai or not bi:
        return 0.0
    return len(ai & bi) / len(ai | bi)


def _language_compat(a, b):
    """L: language overlap."""
    al = split_csv(a.profile.languages)
    bl = split_csv(b.profile.languages)
    if not al or not bl:
        return 0.0
    return len(al & bl) / len(al | bl)


def _availability_compat(a, b):
    """A: availability, meeting & communication cadence alignment."""
    try:
        pa, pb = a.fwb_preferences, b.fwb_preferences
    except FWBPreference.DoesNotExist:
        return 0.5
    score = 0.0
    if pa.availability == pb.availability:
        score += 0.4
    if pa.meeting_preference == pb.meeting_preference:
        score += 0.4
    if pa.communication_preference == pb.communication_preference:
        score += 0.2
    return min(score, 1.0)


def compute_compatibility(a, b):
    """Return (score, components dict) for two verified adults."""
    components = {
        "intention": _intention_compat(a, b),
        "preferences": _preference_compat(a, b),
        "interests": _interests_compat(a, b),
        "language": _language_compat(a, b),
        "availability": _availability_compat(a, b),
    }
    return weighted_score(components), components


def get_or_compute_score(a, b):
    """Cached compatibility score for a pair (symmetric)."""
    lo, hi = sorted([a.pk, b.pk])
    ua = User.objects.get(pk=lo)
    ub = User.objects.get(pk=hi)
    obj = CompatibilityScore.objects.filter(user_a=ua, user_b=ub).first()
    if obj and obj.score > 0:
        return obj
    score, comps = compute_compatibility(ua, ub)
    obj, _ = CompatibilityScore.objects.update_or_create(
        user_a=ua, user_b=ub,
        defaults={"score": score, **comps})
    return obj
