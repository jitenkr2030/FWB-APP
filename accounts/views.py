"""Views for the accounts app: Module 01 (Auth), 04 (Profile), 09 (Privacy)."""
import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render, get_object_or_404
from django.utils import timezone

from accounts.backends import EmailPhoneBackend
from accounts.forms import (
    LoginForm, OTPForm, PhotoUploadForm, PrivacySettingsForm,
    ProfileBasicsForm, PromptAnswerForm, RegistrationForm, SelfieVerificationForm,
)
from accounts.models import (
    DeviceSession, LoginEvent, Profile, ProfilePhoto, ProfilePromptAnswer, User,
    VerificationRecord,
)
from accounts.utils import get_client_ip, is_verified_adult, match_q
from discovery.models import Match
from safety.models import Block

User = get_user_model()


# ---------------------------------------------------------------------------
# Public entry
# ---------------------------------------------------------------------------

def landing(request):
    """Marketing landing page describing INTIMLY's single category: FWB."""
    if request.user.is_authenticated and is_verified_adult(request.user):
        return redirect("discovery:feed")
    return render(request, "accounts/landing.html")


# ---------------------------------------------------------------------------
# Registration & authentication flow (Module 01)
# ---------------------------------------------------------------------------

def register(request):
    """Step 1: contact + mandatory 18+ age gate + policy acceptance."""
    if request.user.is_authenticated:
        return redirect("accounts:verify_status")
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = User(
                email=form.cleaned_data["email"] or None,
                phone=form.cleaned_data["phone"] or None,
                date_of_birth=form.cleaned_data["date_of_birth"],
                is_age_assured=True,
                policies_accepted_at=timezone.now(),
                referral_code=secrets.token_hex(5)[:10].upper(),
            )
            user.set_password(form.cleaned_data["password"])
            user.save()
            LoginEvent.objects.create(
                user=user, ip_address=get_client_ip(request),
                user_agent=request.META.get("HTTP_USER_AGENT", "")[:255], success=True)
            request.session["pending_user_id"] = user.pk
            messages.info(request, f"Demo OTP is {settings.INTIMLY_DEMO_OTP} (shown only in dev).")
            return redirect("accounts:verify_otp")
    else:
        form = RegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


def verify_otp(request):
    """Step 2: OTP verification of mobile/email ownership (Module 01)."""
    pending_id = request.session.get("pending_user_id")
    if not pending_id:
        return redirect("accounts:register")
    user = get_object_or_404(User, pk=pending_id)
    if request.method == "POST":
        form = OTPForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data["otp"]
            if code == settings.INTIMLY_DEMO_OTP:
                vtype = "mobile" if user.phone else "email"
                VerificationRecord.objects.create(
                    user=user, verification_type=vtype,
                    status=VerificationRecord.Status.APPROVED,
                    reviewed_at=timezone.now())
                user.verification_level = User.VerificationLevel.BASIC
                user.save(update_fields=["verification_level"])
                user.backend = "accounts.backends.EmailPhoneBackend"
                login(request, user)
                request.session.pop("pending_user_id", None)
                messages.success(request, "Contact verified. Welcome to INTIMLY.")
                return redirect("accounts:profile_basics")
            form.add_error("otp", "Incorrect one-time code.")
    else:
        form = OTPForm()
    return render(request, "accounts/verify_otp.html", {"form": form})


def login_view(request):
    """Secure login (Module 01)."""
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            ident = form.cleaned_data["identifier"]
            pwd = form.cleaned_data["password"]
            backend = EmailPhoneBackend()
            user = backend.authenticate(request, username=ident, password=pwd)
            if user is None:
                form.add_error(None, "Invalid credentials.")
            elif user.account_status in (User.AccountStatus.SUSPENDED, User.AccountStatus.BANNED):
                form.add_error(None, f"Your account is {user.account_status}. Contact support.")
            else:
                login(request, user, backend="accounts.backends.EmailPhoneBackend")
                ip = get_client_ip(request)
                user.last_login_ip = ip
                user.save(update_fields=["last_login_ip"])
                LoginEvent.objects.create(
                    user=user, ip_address=ip,
                    user_agent=request.META.get("HTTP_USER_AGENT", "")[:255], success=True)
                DeviceSession.objects.update_or_create(
                    user=user, ip_address=ip,
                    defaults={"device_label": request.META.get("HTTP_USER_AGENT", "")[:120],
                              "user_agent": request.META.get("HTTP_USER_AGENT", "")[:255],
                              "is_current": True})
                if user.has_unrestricted_access:
                    return redirect("discovery:feed")
                return redirect("accounts:verify_status")
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounts:landing")


# ---------------------------------------------------------------------------
# Onboarding & profile management (Module 04)
# ---------------------------------------------------------------------------

@login_required
def verify_status(request):
    """Verification dashboard — unverified users land here instead of discovery."""
    user = request.user
    records = user.verifications.all()
    if request.method == "POST" and "submit_selfie" in request.POST:
        form = SelfieVerificationForm(request.POST, request.FILES)
        if form.is_valid():
            VerificationRecord.objects.create(
                user=user, verification_type=VerificationRecord.VerificationType.SELFIE,
                reference_image=form.cleaned_data["reference_image"],
                status=VerificationRecord.Status.PENDING)
            messages.success(request, "Selfie submitted for review.")
            return redirect("accounts:verify_status")
    else:
        form = SelfieVerificationForm()
    return render(request, "accounts/verify_status.html", {"records": records, "form": form})


@login_required
def profile_basics(request):
    """Step 3 of onboarding + ongoing profile edit (Module 04)."""
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileBasicsForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            if profile.completeness_pct >= 80 and not profile.profile_completed_at:
                profile.profile_completed_at = timezone.now()
                profile.save(update_fields=["profile_completed_at"])
            messages.success(request, "Profile saved.")
            if not request.user.has_unrestricted_access:
                return redirect("accounts:verify_status")
            return redirect("accounts:my_profile")
    else:
        form = ProfileBasicsForm(instance=profile)
    return render(request, "accounts/profile_edit.html", {"form": form})


@login_required
def my_profile(request):
    """View own profile with completeness indicator (Module 04)."""
    profile = request.user.profile
    return render(request, "accounts/my_profile.html", {"profile": profile})


@login_required
def my_photos(request):
    """Upload, reorder and delete profile photos (Module 04)."""
    profile = request.user.profile
    if request.method == "POST":
        if "upload" in request.POST:
            form = PhotoUploadForm(request.POST, request.FILES)
            if form.is_valid():
                next_order = profile.photos.count()
                ProfilePhoto.objects.create(
                    profile=profile, image=form.cleaned_data["image"],
                    is_private=form.cleaned_data.get("is_private", False),
                    caption=form.cleaned_data.get("caption", ""),
                    order=next_order, is_approved=True)
                messages.success(request, "Photo uploaded.")
        elif "delete" in request.POST:
            profile.photos.filter(pk=request.POST.get("delete")).delete()
        return redirect("accounts:my_photos")
    form = PhotoUploadForm()
    return render(request, "accounts/my_photos.html", {"profile": profile, "form": form})


@login_required
def my_prompts(request):
    """Profile prompts and answers (Module 04)."""
    profile = request.user.profile
    if request.method == "POST":
        form = PromptAnswerForm(request.POST)
        if form.is_valid():
            ProfilePromptAnswer.objects.update_or_create(
                profile=profile, prompt=form.cleaned_data["prompt"],
                defaults={"answer": form.cleaned_data["answer"]})
            messages.success(request, "Prompt answer saved.")
            return redirect("accounts:my_prompts")
    else:
        form = PromptAnswerForm()
    return render(request, "accounts/my_prompts.html", {"profile": profile, "form": form})


# ---------------------------------------------------------------------------
# Privacy & visibility controls (Module 09)
# ---------------------------------------------------------------------------

@login_required
def privacy_settings(request):
    """Incognito, profile visibility, location privacy (Module 09)."""
    profile = request.user.profile
    if request.method == "POST":
        form = PrivacySettingsForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Privacy settings updated.")
            return redirect("accounts:privacy_settings")
    else:
        form = PrivacySettingsForm(instance=profile)
    return render(request, "accounts/privacy_settings.html", {"form": form})


@login_required
def account_lifecycle(request):
    """Pause / reactivate / delete account, device & session management."""
    user = request.user
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "pause":
            user.account_status = User.AccountStatus.PAUSED
            user.save(update_fields=["account_status"])
            messages.info(request, "Your profile is paused and hidden from discovery.")
        elif action == "reactivate":
            user.account_status = User.AccountStatus.ACTIVE
            user.save(update_fields=["account_status"])
            messages.success(request, "Profile reactivated.")
        elif action == "delete":
            user.account_status = User.AccountStatus.DELETED
            user.is_active = False
            user.save(update_fields=["account_status", "is_active"])
            logout(request)
            messages.info(request, "Account deletion requested.")
            return redirect("accounts:landing")
        return redirect("accounts:account_lifecycle")
    sessions = user.sessions.all()
    return render(request, "accounts/account_lifecycle.html", {"sessions": sessions})


@login_required
def data_export(request):
    """Download personal data (Module 09)."""
    user = request.user
    profile = user.profile
    lines = [
        f"INTIMLY personal data export for {user.email or user.phone}",
        f"Display name: {profile.display_name}",
        f"Verified age: {user.display_age}",
        f"Verification level: {user.verification_level}",
        f"City: {profile.city}, Country: {profile.country}",
        f"Interests: {profile.interests}",
        f"Photos: {profile.photos.count()}",
    ]
    content = "\n".join(lines)
    response = HttpResponse(content, content_type="text/plain")
    response["Content-Disposition"] = 'attachment; filename="intimly_data_export.txt"'
    return response


# ---------------------------------------------------------------------------
# Public profile of another member (shown only in matched / discovery context)
# ---------------------------------------------------------------------------

@login_required
def public_profile(request, user_id):
    """View another member's profile. Approximate location only; no GPS."""
    other = get_object_or_404(User, pk=user_id)
    if other.pk == request.user.pk:
        return redirect("accounts:my_profile")
    other_profile = other.profile
    blocked = Block.objects.filter(blocker=request.user, blocked=other).exists()
    matched = Match.objects.filter(is_active=True).filter(match_q(request.user, other)).exists()
    return render(request, "accounts/public_profile.html", {
        "other": other, "other_profile": other_profile,
        "blocked": blocked, "matched": matched,
    })
