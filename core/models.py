from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Service(models.Model):
    """Service type such as billing, enquiry, support."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    prefix = models.CharField(max_length=5, help_text="Short code prefix for tokens, e.g. B for billing")
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.name


class Counter(models.Model):
    """Physical/virtual counter that serves one or more services."""

    name = models.CharField(max_length=100)
    services = models.ManyToManyField(Service, related_name="counters")
    location = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.name


class Agent(models.Model):
    """Staff user linked to Django auth user and a primary counter."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="agent_profile")
    primary_counter = models.ForeignKey(Counter, on_delete=models.SET_NULL, null=True, blank=True)
    services = models.ManyToManyField(Service, related_name="agents", blank=True)

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.user.get_username()


class Token(models.Model):
    """Token issued to a customer for a specific service."""

    STATUS_WAITING = "waiting"
    STATUS_IN_SERVICE = "in_service"
    STATUS_COMPLETED = "completed"
    STATUS_NO_SHOW = "no_show"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_WAITING, "Waiting"),
        (STATUS_IN_SERVICE, "In service"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_NO_SHOW, "No show"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="tokens")
    number = models.PositiveIntegerField(help_text="Sequential token number per service per day")
    full_code = models.CharField(max_length=20, help_text="Display token code such as B-12")

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_WAITING)

    created_at = models.DateTimeField(auto_now_add=True)
    called_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    counter = models.ForeignKey(Counter, null=True, blank=True, on_delete=models.SET_NULL, related_name="tokens")
    agent = models.ForeignKey(Agent, null=True, blank=True, on_delete=models.SET_NULL, related_name="tokens")

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.full_code


class DailyTokenSequence(models.Model):
    """Tracks the last issued token number per service per day."""

    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="daily_sequences")
    date = models.DateField()
    last_number = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("service", "date")

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{self.service.name} - {self.date}: {self.last_number}"
