"""Views for premium membership & payments (Module 11).

Freemium model. Non-negotiable: no paid access to unmatched inboxes, no
purchase of consent, no guaranteed matches, no paid bypass of blocks/safety.
"""
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from billing.models import MemberSubscription, Plan, Transaction
from notifications.models import Notification


@login_required
def plans(request):
    """Subscription plans (Module 11)."""
    sub, _ = MemberSubscription.objects.get_or_create(user=request.user)
    return render(request, "billing/plans.html", {"plans": settings.INTIMLY_PLANS, "sub": sub})


@login_required
def subscribe(request, tier):
    """Subscribe / upgrade to a paid tier (Module 11)."""
    if tier not in settings.INTIMLY_PLANS:
        messages.error(request, "Unknown plan.")
        return redirect("billing:plans")
    sub, _ = MemberSubscription.objects.get_or_create(user=request.user)
    plan = settings.INTIMLY_PLANS[tier]
    if plan["price"] > 0:
        Transaction.objects.create(
            user=request.user, txn_type=Transaction.Type.SUBSCRIPTION,
            amount=plan["price"], currency=plan["currency"],
            status=Transaction.Status.SUCCESS, gateway_ref=f"DEMO-{timezone.now().timestamp()}")
    sub.tier = tier
    sub.status = "active"
    sub.monthly_amount = plan["price"]
    sub.auto_renew = request.POST.get("auto_renew") == "on"
    sub.expires_at = timezone.now() + timedelta(days=30)
    sub.save()
    Notification.objects.create(
        user=request.user, category=Notification.Category.SUBSCRIPTION,
        title="Subscription confirmed",
        body=f"You are now on INTIMLY {tier}. Renewal {sub.expires_at:%Y-%m-%d}.")
    messages.success(request, f"You are now on INTIMLY {tier}.")
    return redirect("billing:plans")


@login_required
def cancel(request):
    """Cancel subscription renewal (Module 11). Keeps access until expiry."""
    sub = get_object_or_404(MemberSubscription, user=request.user)
    sub.auto_renew = False
    sub.status = "cancelled"
    sub.save(update_fields=["auto_renew", "status"])
    messages.info(request, "Auto-renewal cancelled. Access continues until expiry.")
    return redirect("billing:plans")


@login_required
def boost(request):
    """Profile boost / discovery spotlight (Module 11).

    Improves visibility only — never forces a match or overrides a decision.
    """
    from discovery.models import Boost
    sub = get_object_or_404(MemberSubscription, user=request.user)
    price = 99
    Transaction.objects.create(
        user=request.user, txn_type=Transaction.Type.BOOST, amount=price,
        status=Transaction.Status.SUCCESS, gateway_ref=f"BOOST-{timezone.now().timestamp()}")
    Boost.objects.create(
        user=request.user, kind="boost",
        starts_at=timezone.now(), ends_at=timezone.now() + timedelta(minutes=30))
    messages.success(request, "Profile boosted for 30 minutes.")
    return redirect("billing:transactions")


@login_required
def transactions(request):
    """Billing history & invoices (Module 11)."""
    txns = request.user.transactions.all()
    return render(request, "billing/transactions.html", {"transactions": txns})
