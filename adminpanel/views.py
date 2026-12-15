"""Views for the admin panel & business management (Module 15).

Private messages, intimate images and identity documents are NOT freely
accessible here. Sensitive access is role-limited and audit-logged.
"""
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User, VerificationRecord
from adminpanel.models import AuditLog
from billing.models import MemberSubscription, Transaction
from discovery.models import Match, Like
from messaging.models import Message
from safety.models import Report, ModerationCase
from support.models import SupportTicket


def _is_staff(user):
    return user.is_authenticated and user.is_staff


staff_required = user_passes_test(_is_staff, login_url="accounts:login")


@login_required
@staff_required
def dashboard(request):
    """Business dashboard with key metrics (Module 15)."""
    now = timezone.now()
    today = now - timedelta(hours=24)
    month_ago = now - timedelta(days=30)
    ctx = {
        "total_users": User.objects.count(),
        "verified_adults": User.objects.exclude(verification_level=User.VerificationLevel.NONE).count(),
        "active_users": User.objects.filter(account_status=User.AccountStatus.ACTIVE).count(),
        "new_today": User.objects.filter(date_joined__gte=today).count(),
        "profile_completion": round(
            sum(p.completeness_pct for p in [u.profile for u in User.objects.all()[:200]]) / max(User.objects.count(), 1)),
        "likes": Like.objects.count(),
        "matches": Match.objects.filter(is_active=True).count(),
        "messages_sent": Message.objects.count(),
        "premium_members": MemberSubscription.objects.exclude(tier="FREE").count(),
        "revenue": Transaction.objects.filter(
            status="success").exclude(txn_type="refund").aggregate(Sum("amount"))["amount__sum"] or 0,
        "refunds": Transaction.objects.filter(txn_type="refund").count(),
        "payment_failures": Transaction.objects.filter(status="failed").count(),
        "pending_verifications": VerificationRecord.objects.filter(status="pending").count(),
        "open_reports": Report.objects.exclude(status="resolved").count(),
        "open_cases": ModerationCase.objects.filter(resolved_at__isnull=True).count(),
        "suspended": User.objects.filter(account_status=User.AccountStatus.SUSPENDED).count(),
        "open_tickets": SupportTicket.objects.exclude(status="closed").count(),
    }
    return render(request, "adminpanel/dashboard.html", ctx)


@login_required
@staff_required
def users(request):
    """User management: search, view, suspend, restrict, ban (Module 15)."""
    q = request.GET.get("q", "")
    qs = User.objects.all().select_related("_profile")
    if q:
        qs = qs.filter(models_q_email_phone_name(q))
    if request.method == "POST":
        u = get_object_or_404(User, pk=request.POST.get("user_id"))
        action = request.POST.get("action")
        old = u.account_status
        if action in dict(User.AccountStatus.choices):
            u.account_status = action
            u.save(update_fields=["account_status"])
            AuditLog.objects.create(
                actor=request.user, action=f"set_status:{action}", target_user=u,
                detail=f"{old} -> {action}")
            messages.success(request, f"{u} status -> {action}.")
        return redirect("adminpanel:users")
    return render(request, "adminpanel/users.html", {"users": qs[:100], "q": q})


def models_q_email_phone_name(q):
    from django.db.models import Q
    return Q(email__icontains=q) | Q(phone__icontains=q) | Q(_profile__display_name__icontains=q)


@login_required
@staff_required
def verifications(request):
    """Verification management (Module 15)."""
    records = VerificationRecord.objects.filter(status="pending").select_related("user")
    if request.method == "POST":
        rec = get_object_or_404(VerificationRecord, pk=request.POST.get("rec_id"))
        decision = request.POST.get("decision")
        rec.status = "approved" if decision == "approve" else "rejected"
        rec.reviewed_at = timezone.now()
        rec.reviewer = request.user
        rec.notes = request.POST.get("notes", "")
        rec.save()
        if rec.status == "approved":
            if rec.verification_type == "selfie":
                rec.user.verification_level = User.VerificationLevel.SELFIE
                rec.user.save(update_fields=["verification_level"])
        AuditLog.objects.create(
            actor=request.user, action=f"verification:{rec.status}", target_user=rec.user,
            detail=rec.verification_type)
        messages.success(request, f"Verification {rec.status}.")
        return redirect("adminpanel:verifications")
    return render(request, "adminpanel/verifications.html", {"records": records})


@login_required
@staff_required
def reports(request):
    """Trust & safety review queue (Module 15)."""
    cases = ModerationCase.objects.filter(resolved_at__isnull=True).select_related(
        "report__reported_user", "report__reporter")
    if request.method == "POST":
        case = get_object_or_404(ModerationCase, pk=request.POST.get("case_id"))
        case.action = request.POST.get("action", "none")
        case.resolved_at = timezone.now()
        case.assigned_to = request.user
        case.save()
        case.report.status = Report.Status.RESOLVED
        case.report.resolved_at = timezone.now()
        case.report.save()
        AuditLog.objects.create(
            actor=request.user, action=f"moderation:{case.action}",
            target_user=case.report.reported_user, detail=case.evidence[:200])
        messages.success(request, "Case resolved.")
        return redirect("adminpanel:reports")
    return render(request, "adminpanel/reports.html", {"cases": cases})


@login_required
@staff_required
def billing_admin(request):
    """Payment management: transactions, failures, refunds (Module 15)."""
    txns = Transaction.objects.all().select_related("user")[:200]
    return render(request, "adminpanel/billing.html", {"transactions": txns})


@login_required
@staff_required
def audit_log(request):
    """Audit logs of sensitive admin actions (Module 15)."""
    logs = AuditLog.objects.all()[:200]
    return render(request, "adminpanel/audit.html", {"logs": logs})
