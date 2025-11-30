from django.db import models

# Desktop/Tkinter/Kivy clients will primarily read from core.Token and related tables.
# Define any additional models for client-specific configuration if needed.


class DisplayScreen(models.Model):
    """Configuration for a public display screen instance."""

    name = models.CharField(max_length=100)
    location = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.name
