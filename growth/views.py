"""Views for referral & growth (Module 16)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from growth.models import PromoCampaign, Referral


@login_required
def referral_page(request):
    """Invite friends, referral tracking & rewards (Module 16).

    Rewards never depend on recruiting people into intimate activity or
    pressuring others to join.
    """
    referrals = request.user.referrals_made.all()
    campaigns = PromoCampaign.objects.filter(is_active=True)
    if request.method == "POST":
        messages.info(request, "Share your code with adults who genuinely want to join INTIMLY.")
    return render(request, "growth/referral.html", {
        "referrals": referrals, "campaigns": campaigns,
        "code": request.user.referral_code})
