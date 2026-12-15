"""Notification delivery channels — Module 12.

Stub implementations for push, email and SMS. In production these wire to a
push service (FCM/APNs), an ESP (email service provider) and an SMS gateway.
SMS is reserved for essential authentication & security messages only.
"""
import logging

logger = logging.getLogger("intimly.notifications")


def send_push(user, title, body, deep_link=None):
    """Push notification (Module 12). Returns True if dispatched (stub)."""
    prefs = getattr(user, "notif_prefs", None)
    if prefs and not prefs.push_enabled:
        return False
    logger.info("[push] user=%s title=%s body=%s link=%s", user.pk, title, body[:60], deep_link)
    return True


def send_email(user, subject, body):
    """Email notification (Module 12). Returns True if dispatched (stub)."""
    prefs = getattr(user, "notif_prefs", None)
    if prefs and not prefs.email_enabled:
        return False
    if not user.email:
        return False
    logger.info("[email] to=%s subject=%s", user.email, subject)
    return True


def send_sms(user, body):
    """SMS — essential auth & security messages ONLY (Module 12)."""
    prefs = getattr(user, "notif_prefs", None)
    if prefs and not prefs.sms_essential_only:
        # sms_essential_only default True; only essential messages go out.
        pass
    if not user.phone:
        return False
    logger.info("[sms] to=%s body=%s", user.phone, body[:60])
    return True


def dispatch(user, category, title, body, deep_link=None):
    """Route a notification to the right channel based on its category."""
    from notifications.models import Notification
    Notification.objects.create(
        user=user, category=category, title=title, body=body, link=deep_link or "")
    send_push(user, title, body, deep_link)
    # Marketing pushes are never emailed/SMSed; essential ones are.
    if category != Notification.Category.MARKETING:
        send_email(user, title, body)
    if category in (Notification.Category.ACCOUNT, Notification.Category.SAFETY,
                    Notification.Category.VERIFICATION):
        send_sms(user, f"{title}: {body[:40]}")
    return True
