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
- MySQL (via the pure-Python `PyMySQL` driver)
- WhiteNoise for static files; runs on Vercel or with Gunicorn (Render)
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

2. Install dependencies:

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
| `DB_SSL` | For hosted MySQL | `True` to connect over TLS (needed by most cloud MySQL providers). |
| `DB_SSL_CA` | No | Path to the provider's CA certificate, if it isn't signed by a public CA (e.g. Aiven's `ca.pem`). |
| `UPI_ID` | No | UPI ID that payment QR codes pay to. |

## Running tests

```bash
python manage.py test service
```

Tests need a MySQL user that can create a test database.

## Deploying to Vercel

1. Import the GitHub repo at https://vercel.com/new. No build settings are needed; `vercel.json` routes every request to `smartcar/wsgi.py`.
2. Add the environment variables above in **Project → Settings → Environment Variables**: `SECRET_KEY`, the `DB_*` values, and `DB_SSL=True`. Leave `DEBUG` unset. Vercel's own hostnames are trusted automatically; add any custom domain to `ALLOWED_HOSTS`.
3. Deploy. Static files are served by WhiteNoise straight from the source folders, so there is no `collectstatic` step.
4. Vercel doesn't run migrations. Run them from your machine against the production database whenever models change:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

   (with your `.env` pointing at the production database).

The database must be reachable from the internet (Vercel functions have no fixed IP), so allow all IPs or use a cloud MySQL provider.

## Deploying to Render

- **Build command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- **Start command:** `gunicorn smartcar.wsgi:application`
- Set the environment variables above in the Render dashboard, including `DB_SSL=True` for a hosted database.
- Turn on **Auto-Deploy** so each push to `main` redeploys. Otherwise use **Manual Deploy → Deploy latest commit**.

Any file used with `{% static %}` must exist in `smartcar/static/`. A missing file makes the page return a 500 when `DEBUG` is off.
