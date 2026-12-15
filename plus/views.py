"""
INTIMLY Plus — v2 gap-closing features (single app).

Each view closes a documented gap from GAP_ANALYSIS.md. Organised by module:

  Module 01 — password reset, 2FA setup, identity doc upload, social sign-in stub
  Module 04 — profile preview, edit history
  Module 06/07 — discovery filters + grid/list + nearby/new/active, match history
  Module 08 — message image/voice/GIF, reactions, delete/unsend, archive,
              report-from-chat, call history
  Module 09 — block phone contacts, selective photo sharing, private album
  Module 10 — trusted contacts, safety check-ins
  Module 11 — coupons, annual plans, refund requests, invoices
  Module 13 — profile assistant, conversation icebreakers, support assistant
  Module 15 — analytics, CMS, promotions, reported profiles, discovery config,
              support ticket queue, compliance
  Module 17 — country/currency/language switcher
"""
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import (
    ContactBlock, CountryConfig, PhotoShareGrant, ProfileEditHistory,
    ProfilePhoto, User, VerificationRecord,
)
from accounts.services import detect_duplicate, record_fraud_signals
from accounts.utils import (
    discoverable_queryset, match_q, verified_adult_required,
)
from adminpanel.models import AuditLog, CMSContent
from ai_engine.moderation import (
    fake_profile_score, moderate_image, moderate_text, prioritize_reports,
    profile_assistant, suggest_icebreakers, support_assistant,
)
from ai_engine.services import get_or_compute_score
from billing.models import Coupon, Invoice, MemberSubscription, RefundRequest, Transaction
from discovery.models import DiscoveryImpression, Match
from growth.models import Promotion
from messaging.models import CallInvitation, Conversation, Message, MessageReaction
from notifications.channels import dispatch
from notifications.models import Notification
from safety.models import Report, SafetyCheckIn, TrustedContact
from support.models import HelpArticle, LegalDocument, SupportTicket

User = get_user_model()


def _is_staff(u):
    return u.is_authenticated and u.is_staff


staff_required = user_passes_test(_is_staff, login_url="accounts:login")


def _remaining(user):
    from accounts.utils import daily_discovery_remaining
    return daily_discovery_remaining(user)


def _get_conversation(request, match_id):
    viewer = request.user
    match_obj = get_object_or_404(Match, pk=match_id)
    if viewer.pk not in (match_obj.user_a_id, match_obj.user_b_id):
        raise Http404
    conv = getattr(match_obj, "conversation", None) or Conversation.objects.create(match=match_obj)
    return match_obj, conv


# ===========================================================================
# Module 01 — Authentication gaps
# ===========================================================================

@login_required
def password_reset_request(request):
    """Password reset — send a verification code (Module 01)."""
    if request.method == "POST":
        ident = request.POST.get("identifier", "").strip()
        try:
            user = User.objects.get(email__iexact=ident) if "@" in ident else User.objects.get(phone=ident)
        except User.DoesNotExist:
            user = None
        if user:
            request.session["reset_user_id"] = user.pk
            messages.info(request, f"Demo reset code is {settings.INTIMLY_DEMO_OTP} (dev only).")
            return redirect("plus:password_reset_confirm")
        messages.error(request, "No account found with that email or mobile.")
    return render(request, "plus/password_reset_request.html")


@login_required
def password_reset_confirm(request):
    """Password reset — verify code & set new password (Module 01)."""
    uid = request.session.get("reset_user_id")
    if not uid:
        return redirect("plus:password_reset_request")
    user = get_object_or_404(User, pk=uid)
    if request.method == "POST":
        code = request.POST.get("code", "")
        pwd = request.POST.get("password", "")
        if code == settings.INTIMLY_DEMO_OTP and len(pwd) >= 10:
            user.set_password(pwd)
            user.save()
            request.session.pop("reset_user_id", None)
            messages.success(request, "Password updated. Please sign in again.")
            return redirect("accounts:login")
        messages.error(request, "Invalid code or password too short (min 10 chars).")
    return render(request, "plus/password_reset_confirm.html")


@login_required
def two_factor_setup(request):
    """Two-factor authentication enrollment (Module 01)."""
    user = request.user
    if request.method == "POST":
        user.two_factor_enabled = request.POST.get("enable") == "on"
        user.save(update_fields=["two_factor_enabled"])
        dispatch(user, Notification.Category.ACCOUNT,
                 "Two-factor authentication updated",
                 f"2FA is now {'enabled' if user.two_factor_enabled else 'disabled'} on your account.")
        messages.success(request, f"2FA {'enabled' if user.two_factor_enabled else 'disabled'}.")
        return redirect("plus:two_factor_setup")
    return render(request, "plus/two_factor_setup.html", {"user": user})


@login_required
def identity_verification(request):
    """Optional identity document verification (Module 10)."""
    if request.method == "POST":
        image = request.FILES.get("document")
        if image:
            VerificationRecord.objects.create(
                user=request.user, verification_type=VerificationRecord.VerificationType.IDENTITY,
                reference_image=image, status=VerificationRecord.Status.PENDING)
            messages.success(request, "Identity document submitted for review.")
            return redirect("accounts:verify_status")
        messages.error(request, "Please upload a document image.")
    return render(request, "plus/identity_verification.html")


def social_login(request, provider):
    """Google / Apple Sign-In stub (Module 01).

    Wires the model fields and backend; real OAuth credentials are configured at
    deploy time. This stub simulates the OAuth callback for demonstration.
    """
    if provider not in ("google", "apple"):
        messages.error(request, "Unknown provider.")
        return redirect("accounts:login")
    email = request.GET.get("email") or f"social.demo+{provider}@intimly.test"
    sub = request.GET.get("sub") or f"{provider}-demo-sub-001"
    user = User.objects.filter(**{f"{provider}_sub": sub}).first()
    if not user:
        import datetime as _dt
        user = User.objects.create(
            email=email, date_of_birth=_dt.date(1995, 1, 1), is_age_assured=True,
            **{f"{provider}_sub": sub}, referral_code=f"SOC{sub[-5:].upper()}")
        user.set_password(settings.SECRET_KEY[:16])
        user.verification_level = User.VerificationLevel.BASIC
        user.save()
    user.backend = "accounts.backends.EmailPhoneBackend"
    login(request, user)
    messages.success(request, f"Signed in via {provider.title()} (demo).")
    return redirect("discovery:feed" if user.has_unrestricted_access else "accounts:verify_status")


# ===========================================================================
# Module 04 / 09 — Profile & privacy gaps
# ===========================================================================

@login_required
def profile_preview(request):
    """Profile preview — view your profile as others see it (Module 04)."""
    profile = request.user.profile
    return render(request, "plus/profile_preview.html",
                  {"profile": profile, "screenshot_warning": True})


@login_required
def edit_history(request):
    """Profile edit history for moderation (Module 04)."""
    history = request.user.profile.edit_history.all()
    return render(request, "plus/edit_history.html", {"history": history})


@login_required
def private_album(request):
    """Private photo album management (Module 09)."""
    profile = request.user.profile
    if request.method == "POST" and "upload" in request.POST:
        image = request.FILES.get("image")
        if image:
            ProfilePhoto.objects.create(
                profile=profile, image=image, is_private=True,
                order=profile.photos.count(), is_approved=True)
            messages.success(request, "Private photo added to your album.")
        return redirect("plus:private_album")
    photos = profile.photos.filter(is_private=True)
    return render(request, "plus/private_album.html", {"photos": photos})


@login_required
def selective_sharing(request):
    """Selective photo sharing — grant/revoke access to private photos (Module 04/09)."""
    profile = request.user.profile
    if request.method == "POST":
        if "grant" in request.POST:
            photo = get_object_or_404(ProfilePhoto, pk=request.POST.get("photo"),
                                      profile=profile, is_private=True)
            grantee = get_object_or_404(User, pk=request.POST.get("user"))
            if Match.objects.filter(is_active=True).filter(match_q(request.user, grantee)).exists():
                PhotoShareGrant.objects.get_or_create(photo=photo, granted_to=grantee)
                messages.success(request, f"Access granted to {grantee.profile.display_name}.")
            else:
                messages.error(request, "You can only share with matched members.")
        elif "revoke" in request.POST:
            PhotoShareGrant.objects.filter(
                pk=request.POST.get("grant"), photo__profile=profile).update(revoked_at=timezone.now())
        return redirect("plus:selective_sharing")
    private_photos = profile.photos.filter(is_private=True)
    matched = [m.other_user(request.user) for m in
               Match.objects.filter(is_active=True).filter(match_q(request.user, request.user))]
    grants = PhotoShareGrant.objects.filter(photo__profile=profile, revoked_at__isnull=True)
    return render(request, "plus/selective_sharing.html",
                  {"private_photos": private_photos, "matched": matched, "grants": grants})


@login_required
def block_contacts(request):
    """Block phone contacts from discovery (Module 09)."""
    if request.method == "POST":
        if "add" in request.POST:
            phone = request.POST.get("phone", "").strip()
            if phone:
                ContactBlock.objects.get_or_create(user=request.user, phone=phone)
                messages.success(request, "Contact blocked from discovery.")
        elif "remove" in request.POST:
            ContactBlock.objects.filter(pk=request.POST.get("remove"), user=request.user).delete()
        return redirect("plus:block_contacts")
    contacts = request.user.blocked_contacts.all()
    return render(request, "plus/block_contacts.html", {"contacts": contacts})


# ===========================================================================
# Module 06 / 07 — Discovery & matching gaps
# ===========================================================================

@login_required
@verified_adult_required
def discovery_filtered(request):
    """Discovery with filters, grid/list toggle, nearby/new/active sorts (Module 06)."""
    viewer = request.user
    qs = discoverable_queryset(viewer)
    verified_only = request.GET.get("verified") == "1"
    age_min = request.GET.get("age_min")
    age_max = request.GET.get("age_max")
    gender = request.GET.get("gender")
    city = request.GET.get("city")
    sort = request.GET.get("sort", "compat")
    if verified_only:
        qs = qs.exclude(verification_level__in=["none", "basic"])
    if gender:
        qs = qs.filter(_profile__gender_identity__icontains=gender)
    if city:
        qs = qs.filter(_profile__city__icontains=city)
    candidates = list(qs)
    if age_min or age_max:
        lo, hi = (int(age_min) if age_min else 18), (int(age_max) if age_max else 99)
        candidates = [c for c in candidates if c.display_age and lo <= c.display_age <= hi]
    if sort == "new":
        candidates.sort(key=lambda u: u.date_joined, reverse=True)
    elif sort == "active":
        candidates.sort(key=lambda u: u.profile.last_active_at or u.date_joined, reverse=True)
    elif sort == "nearby":
        vlat, vlng = viewer.profile.lat or 0, viewer.profile.lng or 0
        candidates.sort(key=lambda u: ((u.profile.lat or 0) - vlat) ** 2 + ((u.profile.lng or 0) - vlng) ** 2)
    else:
        scored = [(get_or_compute_score(viewer, c).score, c) for c in candidates]
        scored.sort(key=lambda t: t[0], reverse=True)
        candidates = [c for _, c in scored]
    view_mode = request.GET.get("view", "grid")
    for c in candidates[:10]:
        DiscoveryImpression.objects.create(viewer=viewer, viewed=c)
    return render(request, "plus/discovery_filtered.html", {
        "candidates": candidates[:10], "view_mode": view_mode, "sort": sort,
        "filters": request.GET.dict(), "remaining": _remaining(viewer)})


@login_required
@verified_adult_required
def match_history(request):
    """Match history including unmatched (Module 07)."""
    viewer = request.user
    qs = Match.objects.filter(match_q(viewer, viewer)).order_by("-created_at")
    enriched = [(m, m.other_user(viewer)) for m in qs]
    return render(request, "plus/match_history.html", {"matches": enriched})


# ===========================================================================
# Module 08 — Messaging gaps
# ===========================================================================

@login_required
def send_image(request, match_id):
    """Image sharing in chat (Module 08). Image moderation runs on send."""
    if request.method == "POST":
        match_obj, conv = _get_conversation(request, match_id)
        image = request.FILES.get("image")
        if image:
            msg = Message.objects.create(conversation=conv, sender=request.user, image=image)
            moderate_image(request.user, image, target_id=msg.pk)
            other = match_obj.other_user(request.user)
            dispatch(other, Notification.Category.MESSAGE, "New photo",
                     f"{request.user.profile.display_name} sent you a photo.")
            messages.success(request, "Photo sent (queued for image moderation).")
    return redirect("messaging:conversation", match_id=match_id)


@login_required
def send_voice(request, match_id):
    """Voice message in chat (Module 08)."""
    if request.method == "POST":
        match_obj, conv = _get_conversation(request, match_id)
        voice = request.FILES.get("voice")
        if voice:
            Message.objects.create(conversation=conv, sender=request.user, voice=voice)
            messages.success(request, "Voice message sent.")
    return redirect("messaging:conversation", match_id=match_id)


@login_required
def send_gif(request, match_id):
    """GIF support in chat (Module 08)."""
    if request.method == "POST":
        match_obj, conv = _get_conversation(request, match_id)
        gif_url = request.POST.get("gif_url", "").strip()
        if gif_url:
            Message.objects.create(conversation=conv, sender=request.user, gif_url=gif_url)
            messages.success(request, "GIF sent.")
    return redirect("messaging:conversation", match_id=match_id)


@login_required
def react_message(request, message_id):
    """Emoji reaction on a message (Module 08)."""
    if request.method != "POST":
        return redirect("messaging:conversation_list")
    msg = get_object_or_404(Message, pk=message_id)
    conv = msg.conversation
    if request.user.pk not in (conv.match.user_a_id, conv.match.user_b_id):
        raise Http404
    emoji = request.POST.get("emoji", "👍")
    MessageReaction.objects.update_or_create(message=msg, user=request.user, defaults={"emoji": emoji})
    return redirect("messaging:conversation", match_id=conv.match_id)


@login_required
def delete_message(request, message_id):
    """Message deletion / unsend (Module 08)."""
    if request.method != "POST":
        return redirect("messaging:conversation_list")
    msg = get_object_or_404(Message, pk=message_id, sender=request.user)
    match_id = msg.conversation.match_id
    msg.deleted_at = timezone.now()
    msg.save(update_fields=["deleted_at"])
    messages.info(request, "Message unsent.")
    return redirect("messaging:conversation", match_id=match_id)


@login_required
def archive_conversation(request, match_id):
    """Archive a conversation (Module 08)."""
    if request.method == "POST":
        match_obj = get_object_or_404(Match, pk=match_id)
        conv = getattr(match_obj, "conversation", None)
        if conv and request.user.pk == match_obj.user_a_id:
            conv.is_archived_by_a = not conv.is_archived_by_a
            conv.save(update_fields=["is_archived_by_a"])
        elif conv and request.user.pk == match_obj.user_b_id:
            conv.is_archived_by_b = not conv.is_archived_by_b
            conv.save(update_fields=["is_archived_by_b"])
        messages.info(request, "Conversation archive toggled.")
    return redirect("messaging:conversation_list")


@login_required
def report_from_chat(request, match_id):
    """Report a member directly from chat (Module 08/10)."""
    match_obj = get_object_or_404(Match, pk=match_id)
    if request.user.pk not in (match_obj.user_a_id, match_obj.user_b_id):
        raise Http404
    other = match_obj.other_user(request.user)
    if request.method == "POST":
        reason = request.POST.get("reason", Report.Reason.OTHER)
        Report.objects.create(
            reporter=request.user, reported_user=other,
            target_type=Report.TargetType.MESSAGE, target_id=match_id,
            reason=reason, detail=request.POST.get("detail", ""),
            risk_level="high" if reason in ("harassment", "scam", "ncii") else "medium",
            status=Report.Status.CLASSIFIED)
        messages.success(request, "Report submitted from chat.")
        return redirect("messaging:conversation", match_id=match_id)
    return render(request, "plus/report_from_chat.html", {"other": other, "match_id": match_id})


@login_required
def call_history(request):
    """Optional call history (Module 08)."""
    viewer = request.user
    calls = (CallInvitation.objects.filter(Q(caller=viewer) | Q(callee=viewer))
             .order_by("-invited_at"))
    return render(request, "plus/call_history.html", {"calls": calls})


# ===========================================================================
# Module 10 — Safety gaps
# ===========================================================================

@login_required
def trusted_contacts(request):
    """Optional trusted contacts (Module 10)."""
    if request.method == "POST":
        if "add" in request.POST:
            TrustedContact.objects.create(
                user=request.user, name=request.POST.get("name", ""),
                phone=request.POST.get("phone", ""))
            messages.success(request, "Trusted contact added.")
        elif "remove" in request.POST:
            TrustedContact.objects.filter(pk=request.POST.get("remove"), user=request.user).delete()
        return redirect("plus:trusted_contacts")
    contacts = request.user.trusted_contacts.all()
    return render(request, "plus/trusted_contacts.html", {"contacts": contacts})


@login_required
def safety_checkins(request):
    """Safety check-ins (Module 10)."""
    if request.method == "POST":
        if "schedule" in request.POST:
            when = request.POST.get("when")
            if when:
                SafetyCheckIn.objects.create(user=request.user, scheduled_for=when)
                messages.success(request, "Safety check-in scheduled.")
        elif "respond" in request.POST:
            ci = get_object_or_404(SafetyCheckIn, pk=request.POST.get("id"), user=request.user)
            ci.responded_at = timezone.now()
            ci.status = request.POST.get("status", "safe")
            ci.save()
            messages.success(request, "Check-in response recorded.")
        return redirect("plus:safety_checkins")
    checkins = request.user.safety_checkins.all()
    return render(request, "plus/safety_checkins.html", {"checkins": checkins})


# ===========================================================================
# Module 11 — Billing gaps
# ===========================================================================

@login_required
def coupons(request):
    """Promotional coupons (Module 11)."""
    if request.method == "POST" and "apply" in request.POST:
        code = request.POST.get("code", "").strip().upper()
        try:
            coupon = Coupon.objects.get(code=code, is_active=True)
            if coupon.uses < coupon.max_uses:
                coupon.uses += 1
                coupon.save(update_fields=["uses"])
                messages.success(request, f"Coupon applied — {coupon.discount_percent}% off next billing.")
            else:
                messages.error(request, "Coupon usage limit reached.")
        except Coupon.DoesNotExist:
            messages.error(request, "Invalid or expired coupon.")
        return redirect("plus:coupons")
    coupons = Coupon.objects.filter(is_active=True)
    return render(request, "plus/coupons.html", {"coupons": coupons})


@login_required
def subscribe_annual(request, tier):
    """Annual subscription plans (Module 11)."""
    if tier not in settings.INTIMLY_PLANS or tier == "FREE":
        messages.error(request, "Unknown plan.")
        return redirect("billing:plans")
    plan = settings.INTIMLY_PLANS[tier]
    annual = plan["price"] * 10  # 2 months free vs monthly
    sub, _ = MemberSubscription.objects.get_or_create(user=request.user)
    Transaction.objects.create(
        user=request.user, txn_type=Transaction.Type.SUBSCRIPTION, amount=annual,
        status=Transaction.Status.SUCCESS, gateway_ref=f"ANNUAL-{timezone.now().timestamp()}")
    sub.tier = tier
    sub.monthly_amount = plan["price"]
    sub.auto_renew = True
    sub.expires_at = timezone.now() + timedelta(days=365)
    sub.save()
    dispatch(request.user, Notification.Category.SUBSCRIPTION, "Annual subscription confirmed",
             f"INTIMLY {tier} annual plan active for 12 months.")
    messages.success(request, f"Annual {tier} plan activated (₹{annual}).")
    return redirect("billing:transactions")


@login_required
def refund_request_view(request):
    """Refund request management (Module 11)."""
    if request.method == "POST":
        txn = None
        tid = request.POST.get("transaction")
        if tid:
            txn = Transaction.objects.filter(pk=tid, user=request.user).first()
        RefundRequest.objects.create(
            user=request.user, transaction=txn, reason=request.POST.get("reason", ""))
        messages.success(request, "Refund request submitted for review.")
        return redirect("plus:refund_list")
    txns = request.user.transactions.filter(status="success")[:20]
    return render(request, "plus/refund_request.html", {"transactions": txns})


@login_required
def refund_list(request):
    refunds = request.user.refund_requests.all()
    return render(request, "plus/refund_list.html", {"refunds": refunds})


@login_required
def invoice_view(request, txn_id):
    """Invoice view (Module 11)."""
    txn = get_object_or_404(Transaction, pk=txn_id, user=request.user)
    invoice, _ = Invoice.objects.get_or_create(
        transaction=txn, defaults={"invoice_number": f"INV-{txn.pk:06d}"})
    return render(request, "plus/invoice.html", {"txn": txn, "invoice": invoice})


# ===========================================================================
# Module 13 — AI assistant gaps
# ===========================================================================

@login_required
def profile_assistant_view(request):
    """Profile assistant — suggestions to improve profile (Module 13)."""
    suggestions = profile_assistant(request.user.profile)
    return render(request, "plus/profile_assistant.html", {"suggestions": suggestions})


@login_required
def icebreakers(request, user_id):
    """Conversation prompts — respectful icebreakers for a matched member (Module 13)."""
    other = get_object_or_404(User, pk=user_id)
    prompts = suggest_icebreakers(other.profile)
    return render(request, "plus/icebreakers.html", {"other": other, "prompts": prompts})


@login_required
def support_assistant_view(request):
    """Support assistant — answer common platform questions (Module 13)."""
    query = request.GET.get("q", "")
    answer = support_assistant(query, HelpArticle.objects.filter(is_published=True)) if query else None
    return render(request, "plus/support_assistant.html", {"query": query, "answer": answer})


# ===========================================================================
# Module 15 — Admin gaps
# ===========================================================================

@login_required
@staff_required
def analytics(request):
    """Analytics — usage, revenue, retention (Module 15)."""
    days = []
    for i in range(7, -1, -1):
        d = (timezone.now() - timedelta(days=i)).date()
        count = User.objects.filter(date_joined__date=d).count()
        days.append((d.isoformat(), count))
    tiers = {t: MemberSubscription.objects.filter(tier=t).count()
             for t, _ in MemberSubscription._meta.get_field("tier").choices}
    revenue = (Transaction.objects.filter(status="success")
               .exclude(txn_type="refund").aggregate(total=Sum("amount"))["total"] or 0)
    return render(request, "plus/analytics.html", {"days": days, "tiers": tiers, "revenue": revenue})


@login_required
@staff_required
def cms(request):
    """CMS — banners, announcements (Module 15)."""
    if request.method == "POST":
        CMSContent.objects.create(
            kind=request.POST.get("kind", "banner"), title=request.POST.get("title", ""),
            body=request.POST.get("body", ""), country=request.POST.get("country", ""))
        AuditLog.objects.create(actor=request.user, action="cms:create")
        messages.success(request, "CMS content created.")
        return redirect("plus:cms")
    items = CMSContent.objects.all()
    return render(request, "plus/cms.html", {"items": items})


@login_required
@staff_required
def promotions(request):
    """Promotion management (Module 15/16)."""
    if request.method == "POST":
        Promotion.objects.create(
            name=request.POST.get("name", ""), code=request.POST.get("code", "").upper(),
            kind=request.POST.get("kind", "discount"), value=request.POST.get("value", 0),
            starts_at=request.POST.get("starts_at"), ends_at=request.POST.get("ends_at"),
            country=request.POST.get("country", ""))
        AuditLog.objects.create(actor=request.user, action="promo:create")
        messages.success(request, "Promotion created.")
        return redirect("plus:promotions")
    promos = Promotion.objects.all()
    return render(request, "plus/promotions.html", {"promos": promos})


@login_required
@staff_required
def reported_profiles(request):
    """Reported-profile review, safety-prioritized (Module 15/13)."""
    qs = prioritize_reports(Report.objects.exclude(status="resolved").order_by("-created_at"))
    return render(request, "plus/reported_profiles.html", {"reports": qs})


@login_required
@staff_required
def discovery_config(request):
    """Discovery management — eligibility & limits config (Module 15)."""
    if request.method == "POST":
        u = get_object_or_404(User, pk=request.POST.get("user_id"))
        u._profile.is_hidden = request.POST.get("hidden") == "on"
        u._profile.save(update_fields=["is_hidden"])
        AuditLog.objects.create(actor=request.user, action="discovery:config", target_user=u)
        messages.success(request, f"Discoverability updated for {u}.")
        return redirect("plus:discovery_config")
    users = User.objects.filter(account_status="active").select_related("_profile")[:50]
    return render(request, "plus/discovery_config.html", {"users": users})


@login_required
@staff_required
def support_tickets_admin(request):
    """Support management — admin ticket queue (Module 15)."""
    if request.method == "POST":
        t = get_object_or_404(SupportTicket, pk=request.POST.get("ticket_id"))
        t.status = request.POST.get("status", t.status)
        t.save(update_fields=["status"])
        AuditLog.objects.create(actor=request.user, action="support:status", target_user=t.user)
        messages.success(request, "Ticket status updated.")
        return redirect("plus:support_tickets_admin")
    tickets = SupportTicket.objects.exclude(status="closed")
    return render(request, "plus/support_tickets_admin.html", {"tickets": tickets})


@login_required
@staff_required
def compliance(request):
    """Compliance — consent records, data requests, retention (Module 15)."""
    verifications = VerificationRecord.objects.filter(status="approved").count()
    data_requests = SupportTicket.objects.filter(topic="privacy").count()
    refunds_pending = RefundRequest.objects.filter(status="requested").count()
    docs = LegalDocument.objects.all()
    return render(request, "plus/compliance.html", {
        "verifications": verifications, "data_requests": data_requests,
        "refunds_pending": refunds_pending, "docs": docs})


# ===========================================================================
# Module 17 — Internationalization
# ===========================================================================

def i18n_settings(request):
    """Country / currency / language switcher (Module 17)."""
    countries = CountryConfig.objects.all()
    if request.method == "POST":
        country = request.POST.get("country")
        lang = request.POST.get("language", "en")
        if country:
            request.session["intimly_country"] = country
            cc = CountryConfig.objects.filter(code=country).first()
            if cc:
                request.session["intimly_currency"] = cc.currency
                request.session["intimly_min_age"] = cc.min_age
                request.session["intimly_language"] = lang or cc.default_language
        messages.success(request, "Regional settings updated.")
        return redirect("plus:i18n_settings")
    current = request.session.get("intimly_country", settings.INTIMLY_MARKET_COUNTRY)
    return render(request, "plus/i18n_settings.html", {"countries": countries, "current": current})


@login_required
def index(request):
    """Hub listing all v2 gap-closing features by module."""
    groups = [
        ("Module 01 — Auth", [
            ("Password reset", "plus:password_reset_request"),
            ("Two-factor setup", "plus:two_factor_setup"),
            ("Identity verification", "plus:identity_verification"),
        ]),
        ("Module 04 / 09 — Profile & privacy", [
            ("Profile preview", "plus:profile_preview"),
            ("Edit history", "plus:edit_history"),
            ("Private album", "plus:private_album"),
            ("Selective sharing", "plus:selective_sharing"),
            ("Block phone contacts", "plus:block_contacts"),
        ]),
        ("Module 06 / 07 — Discovery & matching", [
            ("Filtered discovery", "plus:discovery_filtered"),
            ("Match history", "plus:match_history"),
        ]),
        ("Module 08 — Messaging", [
            ("Call history", "plus:call_history"),
        ]),
        ("Module 10 — Safety", [
            ("Trusted contacts", "plus:trusted_contacts"),
            ("Safety check-ins", "plus:safety_checkins"),
        ]),
        ("Module 11 — Billing", [
            ("Coupons", "plus:coupons"),
            ("Refund request", "plus:refund_request"),
            ("Refund list", "plus:refund_list"),
        ]),
        ("Module 13 — AI", [
            ("Profile assistant", "plus:profile_assistant"),
            ("Support assistant", "plus:support_assistant"),
        ]),
        ("Module 17 — i18n", [
            ("Regional settings", "plus:i18n_settings"),
        ]),
    ]
    if request.user.is_staff:
        groups.append(("Module 15 — Admin", [
            ("Analytics", "plus:analytics"),
            ("CMS", "plus:cms"),
            ("Promotions", "plus:promotions"),
            ("Reported profiles", "plus:reported_profiles"),
            ("Discovery config", "plus:discovery_config"),
            ("Support tickets", "plus:support_tickets_admin"),
            ("Compliance", "plus:compliance"),
        ]))
    return render(request, "plus/index.html", {"groups": groups})
