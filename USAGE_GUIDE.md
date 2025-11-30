# Usage Guide

This guide gives you **exact step-by-step instructions** and commands for setting up, running, and demonstrating the Token Queue Management System.

All commands below assume you run them from the project root folder.

## 1. One-time setup

### 1.1 Create and activate virtual environment

```pwsh
cd C:\Users\Om\projects\token-queue-management-system
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the start of your PowerShell prompt after activation.

### 1.2 Install required packages

```pwsh
pip install django requests
```

### 1.3 Apply database migrations

```pwsh
python manage.py migrate
```

### 1.4 Create an admin (superuser) account

```pwsh
python manage.py createsuperuser
```

Follow the prompts (username, email, password). This user will be used for the admin site and the agent dashboard.

---

## 2. Start the backend server

Whenever you want to run the project:

1. Open a terminal and activate the virtualenv:

   ```pwsh
   cd C:\Users\Om\projects\token-queue-management-system
   .\.venv\Scripts\Activate.ps1
   ```

2. Start the Django development server:

   ```pwsh
   python manage.py runserver
   ```

3. Leave this window open. To stop the server later, press **Ctrl + C** in this terminal.

The server runs at `http://127.0.0.1:8000/`.

---

## 3. Configure data in the admin site (done once per database)

1. In your browser, go to the admin:

   ```
   http://127.0.0.1:8000/admin/
   ```

2. Log in with the superuser you created.

3. In the admin menu you should see sections such as **Core**, **Reporting**, and **Desktop_Clients**. Under **Core**:

   ### 3.1 Create a service
   - Click **Services → Add**.
   - Example values:
     - **Name**: `Billing`
     - **Prefix**: `B`
     - **Description**: `Billing and payments`
     - **Is active**: checked
   - Click **Save**.

   ### 3.2 Create a counter
   - Click **Counters → Add**.
   - Example values:
     - **Name**: `Counter 1`
     - **Location**: `Main desk`
     - **Services**: select `Billing`
     - **Is active**: checked
   - Click **Save**.

   ### 3.3 Create an agent profile
   - Click **Agents → Add**.
   - Example values:
     - **User**: select your superuser (e.g. `om`)
     - **Primary counter**: `Counter 1`
     - **Services**: select `Billing`
   - Click **Save**.

Now the system has at least one service, counter, and agent.

---

## 4. Demo workflow: how to present this project

Use these steps when showing the project to your teacher.

### 4.1 Customer takes a token

1. Open a new browser tab and go to:

   ```
   http://127.0.0.1:8000/
   ```

2. Explain: *"This is the customer screen. The customer chooses the service they need and clicks `Get my token`."*

3. Select the `Billing` service and click **Get my token**.

4. A new page appears showing:
   - A big token code, for example `B-1`.
   - The number of people ahead in the queue.
   - A button to cancel the token.

5. Repeat this step a few times to create multiple tokens (e.g. `B-1`, `B-2`, `B-3`).

### 4.2 Agent dashboard manages the queue

1. Open another browser tab and go to:

   ```
   http://127.0.0.1:8000/agent/
   ```

2. Log in using the same superuser account.

3. Explain: *"This is the agent dashboard. It shows all waiting tokens for the services this agent handles."*

4. The table lists waiting tokens with buttons:
   - **Call next** – moves the next token into "in service".
   - **Complete** – marks a token as finished.
   - **No‑show** – marks a token as missed.

5. Click **Call next** on one of the tokens.
   - That token is now considered "in service".

6. Later, click **Complete** or **No‑show** for that token.

### 4.3 Public display screen

1. Open another browser tab and go to:

   ```
   http://127.0.0.1:8000/display/
   ```

2. Explain: *"This is the public display. It shows which token is being served now and which tokens are next."*

3. While you click **Call next**, **Complete**, or **No‑show** in the agent dashboard, refresh the display page to show how the current and next tokens change.

---

## 5. Optional: Desktop display application

The Tkinter display app shows the same queue information in a desktop window and refreshes automatically.

1. Make sure the Django server is already running (`python manage.py runserver`).

2. Open a **second** PowerShell window and run:

   ```pwsh
   cd C:\Users\Om\projects\token-queue-management-system
   .\.venv\Scripts\Activate.ps1
   python desktop_clients/display_app.py
   ```

3. A window titled **"Queue Display"** will appear with two list areas:
   - Top list: tokens currently being served.
   - Bottom list: upcoming tokens.

4. As you manage tokens from the **agent dashboard**, the desktop display will update every few seconds.

---

## 6. How to stop everything

- Stop the Django server: go to the terminal where it is running and press:

  ```
  Ctrl + C
  ```

- Close the desktop display app: close the Tkinter window normally.

- Deactivate the virtual environment (optional):

  ```pwsh
deactivate
  ```

You can repeat sections 2, 3, and 4 any time you want to show the project again.
