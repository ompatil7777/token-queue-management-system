from django.urls import path

from . import views

urlpatterns = [
    path("reports/daily/", views.daily_report, name="daily_report"),
]