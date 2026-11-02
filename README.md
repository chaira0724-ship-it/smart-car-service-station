# Smart Car Service Station

A Django web app for running a car service station: customers book services online, mechanics update job status, and admins manage customers, vehicles, bookings, mechanics and bills.

Live demo: https://smart-car-service-station.onrender.com

## Features

**Customer**
- Register and log in
- Add vehicles and book services (General Service, Oil Change, Engine Repair, Brake Service, AC Repair, Wheel Alignment)
- Cancel or reschedule pending bookings
- Get notifications when a booking or bill changes
- View bills and pay by UPI QR code

**Mechanic**
- Log in and see assigned bookings
- Update booking status (Pending, In Progress, Completed)

**Admin**
- Dashboard with booking, revenue and monthly stats
- Manage customers, vehicles, bookings, mechanics and bills
- Assign mechanics to bookings
- Create bills for completed services (total is calculated on the server)
- Django admin at `/admin/`

## Tech stack

- Python 3.12+, Django 6.1
- MySQL (via `mysqlclient`)
- WhiteNoise for static files, Gunicorn in production
- `qrcode` + Pillow for UPI payment QR codes

## Project structure

```
manage.py
smartcar/            # project settings, URLs, templates, static files
  settings.py
  urls.py
  templates/         # all HTML templates (admin/ overrides the Django admin theme)
  static/css/
service/             # main app: models, views, admin, migrations, tests
requirements.txt
```

## Local setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS/Linux
   ```

2. Install dependencies (`mysqlclient` needs MySQL client libraries installed on your machine):

   ```bash
   pip install -r requirements.txt
   ```

3. Create a MySQL database:

   ```sql
   CREATE DATABASE smart_car_service CHARACTER SET utf8mb4;
   ```

4. Copy `.env.example` to `.env` and fill in your values. Keep `DEBUG=True` for local development.

5. Run migrations and create an admin account:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. Start the server and open http://127.0.0.1:8000:

   ```bash
   python manage.py runserver
   ```

## Accounts and logins

| Role | How the account is created | Login page |
|------|----------------------------|------------|
| Admin | `python manage.py createsuperuser` | `/admin/login/` (then `/dashboard/`) |
| Customer | Self sign-up at `/register/` | `/customer-login/` |
| Mechanic | Admin creates a Django user in `/admin/`, then links it to a Mechanic record (the Mechanic's **User** field) | `/mechanic-login/` |

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes in production | Django secret key. The app refuses to start without it when `DEBUG` is off. |
| `DEBUG` | No | `True` for local development. Defaults to `False`. |
| `ALLOWED_HOSTS` | No | Comma-separated hostnames. Defaults to `127.0.0.1,localhost`. Render's hostname is added automatically. |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Yes | MySQL connection details. |
| `UPI_ID` | No | UPI ID that payment QR codes pay to. |

## Running tests

```bash
python manage.py test service
```

Tests need a MySQL user that can create a test database.

## Deploying to Render

- **Build command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- **Start command:** `gunicorn smartcar.wsgi:application`
- Set the environment variables above in the Render dashboard (`DEBUG=False`).
- Turn on **Auto-Deploy** so each push to `main` redeploys. Otherwise use **Manual Deploy → Deploy latest commit**.

Any file used with `{% static %}` must exist in `smartcar/static/`. A missing file makes the page return a 500 when `DEBUG` is off.
