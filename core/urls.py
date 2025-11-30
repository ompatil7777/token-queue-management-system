from django.urls import path

from . import views

urlpatterns = [
    path("", views.customer_new_token, name="customer_new_token"),
    path("token/<int:token_id>/cancel/", views.customer_cancel_token, name="customer_cancel_token"),
    path("agent/", views.agent_dashboard, name="agent_dashboard"),
    path("agent/service/<int:service_id>/next/", views.agent_call_next, name="agent_call_next"),
    path(
        "agent/token/<int:token_id>/<str:new_status>/",
        views.agent_update_token_status,
        name="agent_update_token_status",
    ),
    path("display/", views.display_board, name="display_board"),
]