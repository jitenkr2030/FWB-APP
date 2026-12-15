"""Views for notifications & engagement (Module 12)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from notifications.models import Notification, NotificationPreference


@login_required
def notification_list(request):
    """Notification history (Module 12)."""
    notes = request.user.notifications.all()
    return render(request, "notifications/list.html", {"notifications": notes})


@login_required
def mark_read(request, note_id):
    note = get_object_or_404(Notification, pk=note_id, user=request.user)
    note.read_at = timezone.now()
    note.save(update_fields=["read_at"])
    return redirect("notifications:list")


@login_required
def mark_all_read(request):
    if request.method == "POST":
        request.user.notifications.filter(read_at__isnull=True).update(read_at=timezone.now())
    return redirect("notifications:list")


@login_required
def notification_settings(request):
    """Notification preferences, quiet hours, marketing opt-in (Module 12)."""
    prefs, _ = NotificationPreference.objects.get_or_create(user=request.user)
    if request.method == "POST":
        for f in ["push_enabled", "email_enabled", "sms_essential_only", "marketing_opt_in",
                  "push_match", "push_message", "push_like", "push_safety"]:
            setattr(prefs, f, request.POST.get(f) == "on")
        for t in ["quiet_hours_start", "quiet_hours_end"]:
            val = request.POST.get(t)
            if val:
                setattr(prefs, t, val)
        prefs.save()
        messages.success(request, "Notification preferences saved.")
        return redirect("notifications:settings")
    return render(request, "notifications/settings.html", {"prefs": prefs})
