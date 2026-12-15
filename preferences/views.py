"""Views for FWB preferences & relationship expectations (Module 05)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from preferences.models import Boundary, ExpectationAnswer, FWBPreference


QUESTIONNAIRE = [
    "Friendship and regular communication",
    "Physical intimacy with mutual consent",
    "Casual, non-exclusive expectations",
    "Exclusivity expectations",
    "Privacy and discretion",
    "Frequency of communication",
    "Preferred pace of getting to know someone",
    "Expectations around meeting",
    "Boundaries around sharing personal information",
]


@login_required
def preferences_edit(request):
    """Editable compatibility preferences (NOT relationship categories)."""
    prefs, _ = FWBPreference.objects.get_or_create(user=request.user)
    if request.method == "POST":
        for f in [
            "preferred_age_min", "preferred_age_max", "preferred_genders",
            "orientation_compatibility", "preferred_city", "max_distance_km",
            "preferred_languages", "shared_interests", "lifestyle_match",
            "communication_preference", "meeting_preference", "availability",
            "exclusivity_expectation", "privacy_expectation",
        ]:
            if f in request.POST:
                setattr(prefs, f, request.POST[f])
        prefs.save()
        messages.success(request, "Compatibility preferences saved.")
        return redirect("preferences:edit")
    return render(request, "preferences/edit.html", {"prefs": prefs})


@login_required
def boundaries_edit(request):
    """Boundary management (Module 05). Consent is never automatic."""
    if request.method == "POST":
        if "add" in request.POST:
            Boundary.objects.create(
                user=request.user, kind=request.POST.get("kind"),
                description=request.POST.get("description"))
            messages.success(request, "Boundary added.")
        elif "delete" in request.POST:
            Boundary.objects.filter(pk=request.POST.get("delete"), user=request.user).delete()
        return redirect("preferences:boundaries")
    boundaries = request.user.boundaries.all()
    return render(request, "preferences/boundaries.html", {"boundaries": boundaries})


@login_required
def questionnaire_edit(request):
    """Voluntary FWB expectations questionnaire (Module 05)."""
    if request.method == "POST":
        for q in QUESTIONNAIRE:
            answer = request.POST.get(f"q_{q}", "").strip()
            if answer:
                ExpectationAnswer.objects.update_or_create(
                    user=request.user, question=q, defaults={"answer": answer})
        messages.success(request, "Expectations saved.")
        return redirect("preferences:questionnaire")
    answer_map = {a.question: a.answer for a in request.user.expectation_answers.all()}
    pairs = [(q, answer_map.get(q, "")) for q in QUESTIONNAIRE]
    return render(request, "preferences/questionnaire.html", {"pairs": pairs})
