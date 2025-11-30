from django.contrib import admin

from .models import Agent, Counter, DailyTokenSequence, Service, Token


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "prefix", "is_active")
    search_fields = ("name", "prefix")
    list_filter = ("is_active",)


@admin.register(Counter)
class CounterAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "is_active")
    search_fields = ("name", "location")
    list_filter = ("is_active", "services")


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ("user", "primary_counter")
    search_fields = ("user__username", "user__email")
    filter_horizontal = ("services",)


@admin.register(Token)
class TokenAdmin(admin.ModelAdmin):
    list_display = ("full_code", "service", "status", "created_at", "called_at", "completed_at")
    list_filter = ("service", "status", "created_at")
    search_fields = ("full_code",)


@admin.register(DailyTokenSequence)
class DailyTokenSequenceAdmin(admin.ModelAdmin):
    list_display = ("service", "date", "last_number")
    list_filter = ("service", "date")
