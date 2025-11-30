# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project overview

This repository is a Django 5.x project for a token and queue management system backed by SQLite, with optional Tkinter-based desktop clients for counter operators and display screens.

Top-level layout:
- `tqms_backend/`: Django project configuration (settings, URLs, ASGI/WSGI).
- `core/`: main queueing domain models and web views (customer token issuance, agent console, public display).
- `reporting/`: aggregate reporting models and views.
- `desktop_clients/`: Tkinter desktop apps that talk to the Django backend over HTTP.
- `templates/`: project-wide base template used by app templates.

## Common commands

Assume a Python virtualenv is available (e.g. `.venv`) with Django installed and activated in your shell.

### Database and migrations
- Apply migrations (create/update `db.sqlite3`):
  - `python manage.py migrate`
- Create new migrations after model changes (per app):
  - `python manage.py makemigrations core reporting desktop_clients`

### Running the backend
- Start the development server (default `http://localhost:8000`):
  - `python manage.py runserver`
- Create an admin/staff user for accessing Django admin and staff-only views:
  - `python manage.py createsuperuser`

### Tests
There is no dedicated test runner script; use Django's built-in test runner.

- Run all tests across installed apps:
  - `python manage.py test`
- Run tests for a single app (e.g. `core`):
  - `python manage.py test core`
- Run a specific test case or method (example pattern):
  - `python manage.py test core.tests.YourTestCaseName`

### Linting and formatting
No project-specific linting or formatting configuration files are present (e.g. `pyproject.toml`, `setup.cfg`, or `requirements.txt` that define tools). If you introduce standardized tools (e.g. `ruff`, `flake8`, `black`), also update this section with the canonical commands.

### Desktop client scripts
The Tkinter desktop clients assume the backend is running at `http://localhost:8000` as configured in `desktop_clients/counter_app.py` and `desktop_clients/display_app.py`.

- Launch the counter/agent console for a specific service ID (replace `1` as needed):
  - `python desktop_clients/counter_app.py`
    - Adjust the `service_id` argument in the `if __name__ == "__main__"` block if you need a different service.
- Launch the public display board client:
  - `python desktop_clients/display_app.py`

## High-level architecture

### Django project (`tqms_backend`)
- `settings.py`:
  - Uses `BASE_DIR / 'db.sqlite3'` as the default SQLite database.
  - Registers three main apps in `INSTALLED_APPS`: `core`, `reporting`, and `desktop_clients`, alongside the standard Django contrib apps.
  - Configures templates with `BASE_DIR / 'templates'` as an additional templates directory and `APP_DIRS=True` to pick up app-specific templates.
- `urls.py`:
  - Routes `"admin/"` to Django admin.
  - Includes `core.urls` at the root path (`""`), so all main web endpoints are defined in `core/urls.py`.

### Core domain and web flows (`core` app)

**Models (`core/models.py`)**
- `Service`: type of service (e.g. billing, enquiry) with a `prefix` used to build human-readable token codes.
- `Counter`: represents a physical or virtual counter; many-to-many with `Service` to express which counters serve which services.
- `Agent`: one-to-one profile for a Django auth `User`, linked to a primary `Counter` and associated `Service` instances.
- `Token`:
  - Central entity representing a customer ticket, linked to a `Service`, an optional `Counter` and `Agent`.
  - Tracks numeric `number`, human-friendly `full_code` (e.g. `B-12`), and lifecycle status (`waiting`, `in_service`, `completed`, `no_show`, `cancelled`).
  - Timestamps for creation, when called, and when completed support ordering and reporting.
- `DailyTokenSequence`:
  - Maintains the last issued token `number` per `(service, date)` to generate sequential tokens safely inside a transaction.

**HTTP views and URLs (`core/views.py`, `core/urls.py`)**
- Customer-facing:
  - `customer_new_token` (`""` root path):
    - GET: shows available active services to choose from.
    - POST: within a transaction, increments `DailyTokenSequence`, creates a new `Token`, and renders a confirmation page with the newly issued token and current queue length.
  - `customer_cancel_token` (`"token/<int:token_id>/cancel/"`): allows a waiting token to be cancelled by the customer.
- Agent console (requires authentication via `login_required`):
  - `agent_dashboard` (`"agent/"`):
    - Uses `request.user.agent_profile` and its `primary_counter` to determine which services and tokens to show.
    - Lists active waiting tokens for the agent's services, ordered by creation time.
  - `agent_call_next` (`"agent/service/<int:service_id>/next/"`):
    - Inside a transaction, selects the oldest waiting token for a service, marks it `in_service`, attaches the agent and their primary counter, and then redirects back to the dashboard.
  - `agent_update_token_status` (`"agent/token/<int:token_id>/<str:new_status>/"`):
    - Safely updates a token's status to one of `completed`, `no_show`, or `waiting`, then redirects to the dashboard.
- Public display:
  - `display_board` (`"display/"`):
    - Builds two querysets:
      - `current_tokens`: tokens currently in service, ordered by `called_at`, with related `service` and `counter` fetched.
      - `upcoming_tokens`: the next waiting tokens across services, limited to a small window, ordered by `created_at`.
    - Renders a template intended for wall-mounted display screens.

These views power both browser-based flows (via Django templates) and are also the logical endpoints targeted by the desktop clients.

### Reporting (`reporting` app)

- `DailyServiceStats` model (`reporting/models.py`):
  - Aggregates per-service, per-day metrics: total tokens issued, counts by final status (completed, no-show, cancelled), and an `average_wait_seconds` field for performance tracking.
  - Constrained by `unique_together` on `(service, date)`.
- `daily_report` view (`reporting/views.py`):
  - Decorated with `staff_member_required` so only staff users may access it.
  - Prepares:
    - Ordered list of all `Service` objects.
    - Recent `DailyServiceStats` entries (up to the latest 50), with `select_related("service")` for efficient template access.
  - Renders the `reporting/daily_report.html` template with the above context.
- `reporting/urls.py` defines a `"reports/daily/"` route pointing to `daily_report`, but this URL configuration is not yet wired into `tqms_backend/urls.py`; to expose reporting endpoints, include `"reporting.urls"` under an appropriate path prefix.

### Desktop clients (`desktop_clients` app)

- `DisplayScreen` model (`desktop_clients/models.py`):
  - Simple configuration model for physical display endpoints (name, location, active flag).
- `counter_app.py`:
  - Tkinter `CounterApp` window for agents:
    - Uses `BACKEND_BASE_URL` (`http://localhost:8000`) and a `service_id` parameter.
    - `call_next()` POSTs to `/agent/service/<service_id>/next/` and expects a JSON payload with token `id` and `full_code` to update the UI.
    - `update_status(status)` POSTs to `/agent/token/<token_id>/<status>/` and clears the current token on success.
- `display_app.py`:
  - Tkinter `DisplayApp` window for public viewing:
    - Periodically GETs `/display/` with an `Accept: application/json` header.
    - Expects JSON with `current` and `upcoming` lists and repopulates two listboxes: one for currently served tokens and one for upcoming tokens.

Together, these desktop apps serve as thin UI clients over the HTTP API implemented by the Django views in `core/views.py`.

### Templates

- `templates/base.html` defines the minimal base layout and a `{% block content %}` region.
- Core and reporting views are structured to render templates under their respective app template namespaces (e.g. templates named `core/...` and `reporting/...`), inheriting from the base where appropriate.

## Notes for future changes

- If you add standardized tooling (linting, type checking, packaging) or additional apps/endpoints, update the "Common commands" and "High-level architecture" sections so future Warp instances can reliably run the correct commands and understand new modules.
