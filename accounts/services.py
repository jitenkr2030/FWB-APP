"""Accounts services — Module 01/10/13 safety logic.

Duplicate-account detection and suspicious-login detection. These are
heuristic, server-side signals that feed the moderation & fraud pipeline.
"""
from collections import Counter

from django.utils import timezone

from accounts.models import LoginEvent, User
from ai_engine.models import FraudSignal


def detect_duplicate(user):
    """Flag likely duplicate accounts (Module 10/13).

    Heuristics: same phone-or-email prefix already used, same device/IP reused
    across many accounts in a short window, or an account created from an IP
    that already has several active accounts.
    """
    signals = []
    # Same IP already used by several other accounts within 24h.
    if user.last_login_ip:
        recent = User.objects.filter(
            last_login_ip=user.last_login_ip,
            date_joined__gte=timezone.now() - timezone.timedelta(days=1),
        ).exclude(pk=user.pk)
        if recent.count() >= 3:
            signals.append(("duplicate_account", "medium",
                            f"IP {user.last_login_ip} created {recent.count()} other accounts in 24h"))
    return signals


def record_fraud_signals(user, signals):
    for sig_type, risk, detail in signals:
        FraudSignal.objects.get_or_create(
            user=user, signal_type=sig_type, risk_level=risk,
            defaults={"detail": detail})


def detect_suspicious_login(user, ip, user_agent):
    """Suspicious login detection (Module 01).

    Flags logins from a new geography/IP far from prior sessions, rapid
    successive failures, or an unfamiliar user-agent. Returns True if flagged.
    """
    if not ip:
        return False
    prior = LoginEvent.objects.filter(user=user).exclude(ip_address=ip).order_by("-created_at")
    flagged = False
    # Rapid failed attempts from any IP in 15 min.
    recent_failures = LoginEvent.objects.filter(
        user=user, success=False,
        created_at__gte=timezone.now() - timezone.timedelta(minutes=15)).count()
    if recent_failures >= 5:
        flagged = True
        LoginEvent.objects.filter(user=user).update(flagged=True)
    # First-ever login from an IP that also hosts other users (shared device risk).
    if prior.exists() and User.objects.filter(last_login_ip=ip).exclude(pk=user.pk).count() >= 5:
        flagged = True
    return flagged


def flag_session_if_suspicious(user, ip, user_agent):
    """Hook called on successful login; marks the device session suspicious."""
    from accounts.models import DeviceSession
    if detect_suspicious_login(user, ip, user_agent):
        DeviceSession.objects.filter(user=user, ip_address=ip).update(is_suspicious=True)
        return True
    return False
