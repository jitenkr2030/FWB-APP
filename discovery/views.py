"""
Discovery views — Module 06 (Discovery) & Module 07 (Likes & Matching).

Hard eligibility & safety checks run before scoring. Exact GPS is never exposed.
No payment can force a match or override another person's decision.
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect, render, get_object_or_404
from django.utils import timezone

from accounts.models import User
from accounts.utils import (
    daily_discovery_remaining, discoverable_queryset, match_q, verified_adult_required,
)
from ai_engine.services import get_or_compute_score
from discovery.models import DiscoveryImpression, Like, Match, Pass
from messaging.models import Conversation
from notifications.models import Notification


@login_required
@verified_adult_required
def feed(request):
    """Recommended compatible verified adults (Module 06 functions 1-6)."""
    viewer = request.user
    remaining = daily_discovery_remaining(viewer)
    candidates = list(discoverable_queryset(viewer))
    scored = []
    for cand in candidates:
        cs = get_or_compute_score(viewer, cand)
        scored.append((cs.score, cand, cs))
    scored.sort(key=lambda t: t[0], reverse=True)
    top = scored[:5]
    # Record impressions for the cards displayed (Module 06 function 6).
    for _, cand, _ in top:
        DiscoveryImpression.objects.create(viewer=viewer, viewed=cand)
    return render(request, "discovery/feed.html", {
        "cards": top, "remaining": remaining,
        "show_filters": getattr(viewer.subscription, "is_paid", False),
    })


@login_required
@verified_adult_required
def like(request, user_id):
    """Express interest. If mutual, create exactly one match (Module 07)."""
    if request.method != "POST":
        return redirect("discovery:feed")
    viewer = request.user
    target = get_object_or_404(User, pk=user_id)
    if target.pk == viewer.pk:
        return redirect("discovery:feed")
    Like.objects.get_or_create(from_user=viewer, to_user=target)
    # Mutual like detection -> one match + private conversation.
    if Like.objects.filter(from_user=target, to_user=viewer).exists():
        lo, hi = sorted([viewer.pk, target.pk])
        ua, ub = User.objects.get(pk=lo), User.objects.get(pk=hi)
        with transaction.atomic():
            match_obj, created = Match.objects.get_or_create(
                user_a=ua, user_b=ub, is_active=True)
            if created:
                Conversation.objects.get_or_create(match=match_obj)
                for u in (viewer, target):
                    Notification.objects.create(
                        user=u, category=Notification.Category.MATCH,
                        title="You have a new mutual match",
                        body=f"You and {match_obj.other_user(u).profile.display_name} both liked each other.",
                        link=f"/chat/{match_obj.pk}/")
                messages.success(request, "It's a mutual match! A private chat is now open.")
            else:
                messages.info(request, "You already matched with this member.")
    else:
        messages.info(request, "Like sent. We'll let you know if it's mutual.")
    return redirect("discovery:feed")


@login_required
@verified_adult_required
def pass_profile(request, user_id):
    """Pass so the profile is not re-shown (Module 06)."""
    if request.method == "POST":
        target = get_object_or_404(User, pk=user_id)
        Pass.objects.get_or_create(from_user=request.user, to_user=target)
    return redirect("discovery:feed")


@login_required
@verified_adult_required
def matches(request):
    """Active matches with compatibility summary (Module 07)."""
    viewer = request.user
    qs = Match.objects.filter(is_active=True).filter(Q(user_a=viewer) | Q(user_b=viewer))
    enriched = []
    for m in qs:
        other = m.other_user(viewer)
        cs = get_or_compute_score(viewer, other)
        enriched.append((m, other, cs))
    return render(request, "discovery/matches.html", {"matches": enriched})


@login_required
@verified_adult_required
def match_detail(request, match_id):
    """Match details + compatibility summary (Module 07)."""
    viewer = request.user
    match_obj = get_object_or_404(Match, pk=match_id, is_active=True)
    if viewer.pk not in (match_obj.user_a_id, match_obj.user_b_id):
        from django.http import Http404
        raise Http404
    other = match_obj.other_user(viewer)
    cs = get_or_compute_score(viewer, other)
    return render(request, "discovery/match_detail.html", {
        "match": match_obj, "other": other, "score": cs})


@login_required
@verified_adult_required
def unmatch(request, match_id):
    """Either user can unmatch (Module 07). No payment can override this."""
    if request.method == "POST":
        viewer = request.user
        match_obj = get_object_or_404(Match, pk=match_id)
        if viewer.pk not in (match_obj.user_a_id, match_obj.user_b_id):
            from django.http import Http404
            raise Http404
        match_obj.is_active = False
        match_obj.unmatched_at = timezone.now()
        match_obj.unmatched_by = viewer
        match_obj.save(update_fields=["is_active", "unmatched_at", "unmatched_by"])
        messages.info(request, "You unmatched. The conversation is no longer active.")
    return redirect("discovery:matches")
