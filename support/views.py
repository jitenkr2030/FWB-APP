"""Views for user support & help centre (Module 14)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from support.models import HelpArticle, LegalDocument, SafetyResource, SupportTicket, TicketMessage


def help_centre(request):
    """FAQ & help centre (Module 14)."""
    articles = HelpArticle.objects.filter(is_published=True)
    return render(request, "support/help_centre.html", {"articles": articles})


def article(request, slug):
    art = get_object_or_404(HelpArticle, slug=slug, is_published=True)
    return render(request, "support/article.html", {"article": art})


def safety_resources(request):
    """Emergency resource information & consent/safety education (Module 14)."""
    resources = SafetyResource.objects.all()
    docs = LegalDocument.objects.all()
    return render(request, "support/safety_resources.html", {
        "resources": resources, "docs": docs})


@login_required
def ticket_list(request):
    tickets = request.user.support_tickets.all()
    return render(request, "support/tickets.html", {"tickets": tickets})


@login_required
def ticket_new(request):
    """In-app support tickets (Module 14)."""
    if request.method == "POST":
        ticket = SupportTicket.objects.create(
            user=request.user, subject=request.POST.get("subject", ""),
            topic=request.POST.get("topic", "other"))
        TicketMessage.objects.create(
            ticket=ticket, sender=request.user, body=request.POST.get("body", ""))
        messages.success(request, "Support ticket created.")
        return redirect("support:ticket_detail", ticket_id=ticket.pk)
    return render(request, "support/ticket_new.html")


@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(SupportTicket, pk=ticket_id, user=request.user)
    if request.method == "POST":
        TicketMessage.objects.create(
            ticket=ticket, sender=request.user, body=request.POST.get("body", ""))
        return redirect("support:ticket_detail", ticket_id=ticket.pk)
    return render(request, "support/ticket_detail.html", {"ticket": ticket})
