from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg, Count, F, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from core.models import Service, Token
from .models import DailyServiceStats


@staff_member_required
def daily_report(request: HttpRequest) -> HttpResponse:
    """Simple daily report of total tokens and average waiting time per service."""

    services = Service.objects.all().order_by("name")
    stats = (
        DailyServiceStats.objects.select_related("service")
        .all()
        .order_by("-date", "service__name")[:50]
    )

    context = {"services": services, "stats": stats}
    return render(request, "reporting/daily_report.html", context)
