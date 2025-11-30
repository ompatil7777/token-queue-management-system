# Token Queue Management System

A simple Django-based token and queue management system with:

- Web UI for customers to take a token.
- Web UI for agents to call and complete tokens.
- Public display screen (web page and Tkinter desktop app) showing "Now serving" and "Next" tokens.

This project is suitable as a learning/demo project for explaining how a basic queue management system works.

## Technology

- Python / Django (5.x)
- SQLite database (`db.sqlite3`)
- Tkinter desktop clients using HTTP + JSON to talk to the Django backend

## Project structure

- `tqms_backend/` – Django project (settings, URLs, WSGI/ASGI).
- `core/` – main queue logic (models, views, URLs, templates).
- `reporting/` – reporting models and views (not fully wired into URLs yet).
- `desktop_clients/` – Tkinter apps (`counter_app.py`, `display_app.py`).
- `templates/` – base HTML layout shared across pages.

## Quickstart (development)

These commands assume you are in the project root.

### 1. Create and activate virtual environment

```pwsh
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```pwsh
pip install django requests
```

### 3. Apply database migrations

```pwsh
python manage.py migrate
```

### 4. Create an admin user

```pwsh
python manage.py createsuperuser
```

### 5. Run the development server

```pwsh
python manage.py runserver
```

Visit:

- Customer token page: `http://127.0.0.1:8000/`
- Agent dashboard (login required): `http://127.0.0.1:8000/agent/`
- Public display (web): `http://127.0.0.1:8000/display/`
- Django admin: `http://127.0.0.1:8000/admin/`

### 6. Optionally run the desktop display client

In a second terminal, with the virtualenv activated:

```pwsh
python desktop_clients/display_app.py
```

This opens a Tkinter window that shows the same "Now serving" and "Next tokens" data as the `/display/` page, using JSON from the backend.

## Basic usage flow (high level)

1. **Admin setup (once)**
   - Create services (e.g. Billing, Enquiry) with short prefixes (e.g. `B`, `E`).
   - Create counters and link them to services.
   - Create agent profiles for staff users and assign a primary counter and services.

2. **Customer** opens `/` and picks a service to get the next token number.
3. **Agent** uses `/agent/` (or a future counter client) to call the next token and mark it completed or no-show.
4. **Display screen** at `/display/` (or `display_app.py`) shows current and upcoming tokens.

For more detailed, step-by-step instructions (including the exact sequence of actions to demo to a teacher), see `USAGE_GUIDE.md`.
