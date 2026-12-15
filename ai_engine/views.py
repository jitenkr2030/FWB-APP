"""Views for AI & smart recommendations (Module 13)."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from accounts.models import User
from accounts.utils import match_q
from ai_engine.models import FraudSignal, ModerationFlag
from ai_engine.services import compute_compatibility
from discovery.models import Match


@login_required
def insights(request, user_id):
    """Compatibility insights for a matched member (Module 13).

    A score is a recommendation signal only — it never predicts attraction,
    sexual compatibility or consent.
    """
    viewer = request.user
    other = get_object_or_404(User, pk=user_id)
    score, components = compute_compatibility(viewer, other)
    return render(request, "ai_engine/insights.html", {
        "other": other, "score": score, "components": components})


@login_required
def safety_signals(request):
    """AI safety signals for the viewer's own account (Module 13)."""
    signals = request.user.fraud_signals.all()
    flags = request.user.moderation_flags.all()
    return render(request, "ai_engine/signals.html", {"signals": signals, "flags": flags})
