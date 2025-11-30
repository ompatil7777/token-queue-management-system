from django.db import models
from django.utils import timezone

from core.models import Service


class DailyServiceStats(models.Model):
    """Aggregate statistics per service per day."""

    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="daily_stats")
    date = models.DateField(default=timezone.now)
    total_tokens = models.PositiveIntegerField(default=0)
    completed_tokens = models.PositiveIntegerField(default=0)
    no_show_tokens = models.PositiveIntegerField(default=0)
    cancelled_tokens = models.PositiveIntegerField(default=0)
    average_wait_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("service", "date")

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{self.service.name} - {self.date}"
