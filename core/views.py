from datetime import date

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import DailyTokenSequence, Service, Token


def customer_new_token(request: HttpRequest) -> HttpResponse:
    """Allow a customer to pick a service and receive the next token."""

    services = Service.objects.filter(is_active=True).order_by("name")

    if request.method == "POST":
        service_id = request.POST.get("service_id")
        service = get_object_or_404(Service, id=service_id, is_active=True)

        with transaction.atomic():
            seq, _created = DailyTokenSequence.objects.select_for_update().get_or_create(
                service=service,
                date=date.today(),
                defaults={"last_number": 0},
            )
            seq.last_number += 1
            seq.save(update_fields=["last_number"])

            number = seq.last_number
            full_code = f"{service.prefix}-{number}"

            token = Token.objects.create(
                service=service,
                number=number,
                full_code=full_code,
            )

        waiting_count = Token.objects.filter(service=service, status=Token.STATUS_WAITING).exclude(id=token.id).count()

        return render(
            request,
            "core/token_issued.html",
            {"token": token, "waiting_count": waiting_count},
        )

    return render(request, "core/new_token.html", {"services": services})


def customer_cancel_token(request: HttpRequest, token_id: int) -> HttpResponse:
    token = get_object_or_404(Token, id=token_id, status=Token.STATUS_WAITING)

    if request.method == "POST":
        token.status = Token.STATUS_CANCELLED
        token.save(update_fields=["status"])
        return render(request, "core/token_cancelled.html", {"token": token})

    return render(request, "core/confirm_cancel.html", {"token": token})


@login_required
def agent_dashboard(request: HttpRequest) -> HttpResponse:
    """Show current queue for the agent's primary service/counter."""

    agent = getattr(request.user, "agent_profile", None)
    if not agent or not agent.primary_counter:
        return render(request, "core/agent_no_counter.html")

    services = agent.services.filter(is_active=True)
    active_tokens = (
        Token.objects.filter(service__in=services, status=Token.STATUS_WAITING)
        .order_by("created_at")
        .select_related("service")
    )

    context = {
        "agent": agent,
        "active_tokens": active_tokens,
    }
    return render(request, "core/agent_dashboard.html", context)


@login_required
@transaction.atomic
def agent_call_next(request: HttpRequest, service_id: int) -> HttpResponse:
    """Agent calls the next token for a given service."""

    service = get_object_or_404(Service, id=service_id, is_active=True)

    token = (
        Token.objects.select_for_update()
        .filter(service=service, status=Token.STATUS_WAITING)
        .order_by("created_at")
        .first()
    )

    if token:
        token.status = Token.STATUS_IN_SERVICE
        token.called_at = date.today()
        token.agent = getattr(request.user, "agent_profile", None)
        if token.agent:
            token.counter = token.agent.primary_counter
        token.save()

    return redirect("agent_dashboard")


@login_required
def agent_update_token_status(request: HttpRequest, token_id: int, new_status: str) -> HttpResponse:
    token = get_object_or_404(Token, id=token_id)

    if new_status not in {
        Token.STATUS_COMPLETED,
        Token.STATUS_NO_SHOW,
        Token.STATUS_WAITING,
    }:
        return redirect("agent_dashboard")

    token.status = new_status
    token.save(update_fields=["status"])

    return redirect("agent_dashboard")


def display_board(request: HttpRequest) -> HttpResponse:
    """Public display: currently serving and next tokens across services.

    This endpoint supports both HTML (for browsers) and JSON (for desktop
    display clients). If the request's "Accept" header prefers JSON, a
    JSON payload with "current" and "upcoming" lists is returned.
    """

    current_tokens = (
        Token.objects.filter(status=Token.STATUS_IN_SERVICE)
        .select_related("service", "counter")
        .order_by("called_at")
    )

    upcoming_tokens = (
        Token.objects.filter(status=Token.STATUS_WAITING)
        .select_related("service")
        .order_by("created_at")[:10]
    )

    # If the client explicitly asks for JSON (e.g. desktop Tkinter app),
    # return a structured payload instead of HTML.
    accept_header = request.headers.get("Accept", "")
    if "application/json" in accept_header:
        current_payload = [
            {
                "id": token.id,
                "full_code": token.full_code,
                "service": token.service.name,
                "counter": token.counter.name if token.counter else "",
            }
            for token in current_tokens
        ]

        upcoming_payload = [
            {
                "id": token.id,
                "full_code": token.full_code,
                "service": token.service.name,
            }
            for token in upcoming_tokens
        ]

        return JsonResponse({"current": current_payload, "upcoming": upcoming_payload})

    # Default: render HTML template for browser-based display boards.
    return render(
        request,
        "core/display_board.html",
        {"current_tokens": current_tokens, "upcoming_tokens": upcoming_tokens},
    )
