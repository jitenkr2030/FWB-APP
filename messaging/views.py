"""Views for private messaging & communication (Module 08).

Messaging is only available after a mutual match. Calls only after a mutual
match and explicit acceptance of the call invitation.
"""
import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Q
from django.utils import timezone

from accounts.utils import match_q
from discovery.models import Match
from messaging.models import CallInvitation, Conversation, Message
from notifications.models import Notification

SUSPICIOUS_LINK_RE = re.compile(r"https?://\S+", re.I)
SPAM_PATTERNS = ["send money", "crypto", "investment", "click here to verify"]


def _check_content(sender, body):
    """Lightweight spam / suspicious-link detection (Module 08/13)."""
    flags = {}
    if SUSPICIOUS_LINK_RE.search(body or ""):
        flags["flagged_link"] = True
    if any(p in (body or "").lower() for p in SPAM_PATTERNS):
        flags["flagged_spam"] = True
    return flags


@login_required
def conversation_list(request):
    """List of active match-based chats (Module 08)."""
    viewer = request.user
    match_ids = Match.objects.filter(is_active=True).filter(
        Q(user_a=viewer) | Q(user_b=viewer)).values_list("pk", flat=True)
    convs = Conversation.objects.filter(match_id__in=match_ids).select_related(
        "match__user_a", "match__user_b")
    enriched = [(c, c.match.other_user(viewer)) for c in convs]
    return render(request, "messaging/conversation_list.html", {"conversations": enriched})


@login_required
def conversation_detail(request, match_id):
    """A private chat between two matched members (Module 08)."""
    viewer = request.user
    match_obj = get_object_or_404(Match, pk=match_id, is_active=True)
    if viewer.pk not in (match_obj.user_a_id, match_obj.user_b_id):
        raise Http404
    conv = getattr(match_obj, "conversation", None) or Conversation.objects.create(match=match_obj)
    other = match_obj.other_user(viewer)
    if request.method == "POST" and "body" in request.POST:
        body = request.POST.get("body", "").strip()
        if body:
            flags = _check_content(viewer, body)
            Message.objects.create(conversation=conv, sender=viewer, body=body, **flags)
            Notification.objects.create(
                user=other, category=Notification.Category.MESSAGE,
                title="New message",
                body=f"{viewer.profile.display_name} sent you a message.",
                link=f"/chat/{match_obj.pk}/")
            if flags:
                messages.warning(request, "Your message was flagged for review (suspicious content).")
        return redirect("messaging:conversation", match_id=match_obj.pk)
    msgs = conv.messages.order_by("sent_at")
    # Mark messages from the other user as read.
    msgs.filter(sender=other, read_at__isnull=True).update(read_at=timezone.now())
    calls = conv.call_invitations.order_by("-invited_at")[:10]
    return render(request, "messaging/conversation.html", {
        "match": match_obj, "conv": conv, "other": other,
        "messages": msgs, "calls": calls})


@login_required
def call_invite(request, match_id):
    """Permission-based call invitation (Module 08)."""
    if request.method != "POST":
        return redirect("messaging:conversation", match_id=match_id)
    viewer = request.user
    match_obj = get_object_or_404(Match, pk=match_id, is_active=True)
    if viewer.pk not in (match_obj.user_a_id, match_obj.user_b_id):
        raise Http404
    conv = getattr(match_obj, "conversation", None) or Conversation.objects.create(match=match_obj)
    other = match_obj.other_user(viewer)
    CallInvitation.objects.create(
        conversation=conv, caller=viewer, callee=other,
        kind=request.POST.get("kind", "audio"))
    Notification.objects.create(
        user=other, category=Notification.Category.MESSAGE,
        title=f"Incoming {request.POST.get('kind', 'audio')} call",
        body=f"{viewer.profile.display_name} is inviting you to a call. Accept only if you consent.",
        link=f"/chat/{match_obj.pk}/")
    messages.info(request, "Call invitation sent. The call starts only when the other person accepts.")
    return redirect("messaging:conversation", match_id=match_obj.pk)


@login_required
def call_respond(request, call_id):
    """Accept or reject a call invitation (Module 08). Either can block."""
    if request.method != "POST":
        return redirect("messaging:conversation_list")
    viewer = request.user
    call = get_object_or_404(CallInvitation, pk=call_id)
    if viewer.pk != call.callee_id:
        raise Http404
    decision = request.POST.get("decision")
    if decision == "accept":
        call.status = CallInvitation.Status.ACCEPTED
        call.started_at = timezone.now()
    elif decision == "reject":
        call.status = CallInvitation.Status.REJECTED
    elif decision == "block":
        call.status = CallInvitation.Status.BLOCKED
    call.save(update_fields=["status", "started_at"])
    return redirect("messaging:conversation", match_id=call.conversation.match_id)


@login_required
def conversation_mute(request, match_id):
    viewer = request.user
    match_obj = get_object_or_404(Match, pk=match_id)
    conv = getattr(match_obj, "conversation", None)
    if conv and viewer.pk in (match_obj.user_a_id, match_obj.user_b_id):
        if viewer.pk == match_obj.user_a_id:
            conv.is_muted_by_a = not conv.is_muted_by_a
        else:
            conv.is_muted_by_b = not conv.is_muted_by_b
        conv.save()
    return redirect("messaging:conversation", match_id=match_id)
