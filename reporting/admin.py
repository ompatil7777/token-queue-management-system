from django.contrib import admin

from .models import DailyServiceStats


@admin.register(DailyServiceStats)
class DailyServiceStatsAdmin(admin.ModelAdmin):
    list_display = (
        "service",
        "date",
        "total_tokens",
        "completed_tokens",
        "no_show_tokens",
        "cancelled_tokens",
        "average_wait_seconds",
    )
    list_filter = ("service", "date")
