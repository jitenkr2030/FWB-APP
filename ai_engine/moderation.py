"""
AI moderation & assistant services — Module 13.

Improves safety and compatibility rather than making sensitive personal
decisions automatically. All flags are recommendation signals queued for human
review; they never auto-ban or auto-match.
"""
import re

from accounts.models import User
from ai_engine.models import FraudSignal, ModerationFlag

# --- Lexicons (illustrative; production uses a trained classifier) ----------
HARASSMENT_PATTERNS = [
    r"\b(kill|rape|threat|beat|destroy)\b.*\byou\b",
    r"\b(stupid|ugly|worthless|slut|whore)\b",
    r"\bi will (find|come to|hurt)\b",
]
SCAM_PATTERNS = [
    r"\b(send|transfer|deposit).{0,20}(money|cash|crypto|bitcoin|upi)\b",
    r"\b(investment|guaranteed return|double your)\b",
    r"\b(help me.{0,20}(fund|raise|loan))\b",
]
SPAM_PATTERNS = [
    r"(?:https?://\S+\s){2,}",            # many links
    r"\b(buy now|click here|limited offer|free gift)\b",
    r"(.)\1{6,}",                          # character spam
]
SUSPICIOUS_LINK_RE = re.compile(r"https?://\S+", re.I)

PROHIBITED_IMAGE_HINTS = ["explicit", "underage", "violence"]  # used by stub only


def _matches(patterns, text):
    low = (text or "").lower()
    for p in patterns:
        if re.search(p, low, re.I):
            return True
    return False


def moderate_text(user, text, target_id=None):
    """Text moderation: harassment, scam, spam, suspicious link (Module 13).

    Returns a dict of flags and creates ModerationFlag rows for human review.
    """
    flags = {
        "harassment": _matches(HARASSMENT_PATTERNS, text),
        "scam": _matches(SCAM_PATTERNS, text),
        "spam": _matches(SPAM_PATTERNS, text),
        "suspicious_link": bool(SUSPICIOUS_LINK_RE.search(text or "")),
    }
    if any(flags.values()) and user:
        kind = next((k for k, v in flags.items() if v), "text")
        ModerationFlag.objects.create(
            user=user, flag_type="text" if kind != "harassment" else "harassment",
            severity="high" if kind in ("harassment", "scam") else "medium",
            target_id=target_id, reviewed=False)
        if kind == "scam":
            FraudSignal.objects.get_or_create(
                user=user, signal_type="scam_pattern", risk_level="high",
                defaults={"detail": f"Scam pattern in message: {(text or '')[:80]}"})
        elif kind == "spam":
            FraudSignal.objects.get_or_create(
                user=user, signal_type="spam_pattern", risk_level="low",
                defaults={"detail": "Spam pattern flagged"})
    return flags


def moderate_image(user, image=None, target_id=None):
    """Image moderation stub (Module 13).

    In production this calls a vision model to detect prohibited/abusive
    imagery (non-consensual, underage, violence). Here it returns a pending
    flag for human review.
    """
    if user:
        ModerationFlag.objects.create(
            user=user, flag_type="prohibited_imagery", severity="high",
            target_id=target_id, reviewed=False)
    return {"pending_human_review": True}


def fake_profile_score(user):
    """Fake-profile detection score (Module 13). 0..1 heuristic."""
    score = 0.0
    profile = getattr(user, "_profile", None)
    if not profile:
        return 1.0
    if not profile.photos.exists():
        score += 0.4
    if not profile.about_me:
        score += 0.2
    if not profile.interests:
        score += 0.15
    if user.date_joined and (timezone.now() - user.date_joined).days < 1:
        score += 0.15
    if profile.display_name.lower() in {"user", "test", "admin", "anonymous"}:
        score += 0.1
    return min(score, 1.0)


def profile_assistant(profile):
    """Profile assistant — suggest profile improvements (Module 13)."""
    suggestions = []
    if not profile.about_me:
        suggestions.append("Add an 'about me' — members with a bio get far more matches.")
    if len(profile.about_me) < 40:
        suggestions.append("Expand your bio: mention what you value in a FWB dynamic and a hobby or two.")
    if not profile.interests:
        suggestions.append("Add interests so the compatibility engine can rank shared hobbies.")
    if profile.photos.count() < 2:
        suggestions.append("Add at least two photos — completeness improves discovery ranking.")
    if not profile.prompt_answers.exists():
        suggestions.append("Answer a profile prompt to give others an easy conversation starter.")
    if not suggestions:
        suggestions.append("Your profile looks strong — consider refreshing your photos monthly.")
    return suggestions


CONVERSATION_PROMPTS = [
    "What does a great low-key evening look like for you?",
    "Any shared interests we could build a plan around?",
    "How do you like to get to know someone before meeting?",
    "What's your preferred pace — chat a bit first or meet soon?",
    "What matters most to you in a FWB dynamic?",
]


def suggest_icebreakers(other_profile):
    """Conversation prompts — respectful icebreakers (Module 13)."""
    base = list(CONVERSATION_PROMPTS)
    interests = [i.strip() for i in (other_profile.interests or "").split(",") if i.strip()]
    if interests:
        base.insert(0, f"You're into {interests[0]} — what got you started?")
    return base[:5]


def support_assistant(query, help_articles):
    """Support assistant — answer common platform questions (Module 13).

    Lightweight keyword match against help articles.
    """
    q = (query or "").lower()
    best, best_score = None, 0
    for a in help_articles:
        score = sum(1 for w in q.split() if w in (a.title + " " + a.body).lower())
        if score > best_score:
            best, best_score = a, score
    if best and best_score > 0:
        return {"article": best, "confidence": min(best_score / 5.0, 1.0)}
    return None


def prioritize_reports(reports):
    """Safety prioritization — order reports for human review (Module 13).

    Critical/high-risk reports first, then oldest.
    """
    weight = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    return sorted(reports, key=lambda r: (weight.get(r.risk_level, 9), r.created_at))


# Avoid "unused import" if timezone not used elsewhere.
from django.utils import timezone  # noqa: E402
