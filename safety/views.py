"""Views for trust, safety & moderation (Module 10)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from safety.models import Block, ModerationAppeal, ModerationCase, Report


RISK_BY_REASON = {
    Report.Reason.NON_CONSENSUAL: "critical",
    Report.Reason.UNDERAGE: "critical",
    Report.Reason.SCAM: "high",
    Report.Reason.FAKE_PROFILE: "medium",
    Report.Reason.DUPLICATE: "low",
    Report.Reason.HARASSMENT: "high",
    Report.Reason.SUSPICIOUS_LINK: "medium",
    Report.Reason.OTHER: "low",
}


@login_required
def safety_centre(request):
    """Trust, safety & user verification hub (Module 10)."""
    reports = request.user.reports_filed.all()
    blocks = request.user.blocks_made.all()
    return render(request, "safety/centre.html", {"reports": reports, "blocks": blocks})


@login_required
def report_user(request, user_id):
    """Submit a report -> automated risk classification -> human review (Mod 10)."""
    reported = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        reason = request.POST.get("reason", Report.Reason.OTHER)
        report = Report.objects.create(
            reporter=request.user, reported_user=reported,
            target_type=request.POST.get("target_type", Report.TargetType.PROFILE),
            target_id=user_id, reason=reason,
            detail=request.POST.get("detail", ""),
            risk_level=RISK_BY_REASON.get(reason, "low"))
        report.status = Report.Status.CLASSIFIED
        report.save(update_fields=["status"])
        ModerationCase.objects.create(report=report, evidence=request.POST.get("detail", ""))
        messages.success(request, "Report submitted. Our Trust & Safety team will review it.")
        return redirect("safety:centre")
    return render(request, "safety/report.html", {"reported": reported})


@login_required
def block_user(request, user_id):
    """Block a member; they never appear in discovery again (Module 10)."""
    if request.method == "POST":
        target = get_object_or_404(User, pk=user_id)
        Block.objects.get_or_create(blocker=request.user, blocked=target)
        messages.info(request, f"{target.profile.display_name} blocked.")
    return redirect("safety:centre")


@login_required
def unblock(request, user_id):
    if request.method == "POST":
        Block.objects.filter(blocker=request.user, blocked_id=user_id).delete()
        messages.info(request, "Member unblocked.")
    return redirect("safety:centre")


@login_required
def my_reports(request):
    reports = request.user.reports_filed.all()
    return render(request, "safety/my_reports.html", {"reports": reports})


@login_required
def appeal(request, case_id):
    """Appeal a moderation decision (Module 10)."""
    case = get_object_or_404(ModerationCase, pk=case_id)
    if request.method == "POST":
        ModerationAppeal.objects.create(
            case=case, appellant=request.user, reason=request.POST.get("reason", ""))
        messages.success(request, "Appeal submitted.")
        return redirect("safety:my_reports")
    return render(request, "safety/appeal.html", {"case": case})
