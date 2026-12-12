<div align="center">

# 🚗 Smart Car Service Station Management System

<a href="https://github.com/chaira0724-ship-it/smart-car-service-station">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1000&color=2563EB&center=true&vCenter=true&width=640&lines=Book+car+services+online;Assign+mechanics+and+track+status;Bills+with+UPI+QR+payment;Python+%C2%B7+Django+%C2%B7+MySQL" alt="Typing animation" />
</a>

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel&logoColor=white)

![Last commit](https://img.shields.io/github/last-commit/chaira0724-ship-it/smart-car-service-station)
![Repo size](https://img.shields.io/github/repo-size/chaira0724-ship-it/smart-car-service-station)
![Stars](https://img.shields.io/github/stars/chaira0724-ship-it/smart-car-service-station?style=social)

**KLE SNC · BCA V Semester Project**

[Features](#-features) · [Workflow](#-workflow) · [Architecture](#-architecture) · [Database](#-database-design) · [Setup](#-local-setup) · [Deploy](#-deploying-to-vercel)

</div>

---

## 📖 About

A web app that replaces paper registers at a car service station. Customers book services online, the administrator assigns mechanics and manages billing, and mechanics update the job status as they work.

Three user roles: **Administrator**, **Customer** and **Mechanic**, each with their own login and dashboard.

## ✨ Features

<table>
<tr>
<td width="33%" valign="top">

### 👤 Customer
- Register and log in
- Add vehicles
- Book services (General Service, Oil Change, Engine Repair, Brake Service, AC Repair, Wheel Alignment)
- Track booking status
- Cancel or reschedule pending bookings
- Notifications on booking and bill changes
- View bills and pay by UPI QR

</td>
<td width="33%" valign="top">

### 🔧 Mechanic
- Log in to the mechanic dashboard
- See assigned bookings
- Check vehicle and service details
- Update status: Pending → In Progress → Completed

</td>
<td width="33%" valign="top">

### 🛠️ Administrator
- Dashboard: customers, vehicles, bookings, mechanics, revenue, monthly stats
- Manage customers, vehicles, bookings, mechanics, bills
- Assign mechanics to bookings
- Bills: **Total = Service Charge + Parts Charge** (auto-filled in the browser, recalculated on the server)
- Django admin at `/admin/`

</td>
</tr>
</table>

## 🔄 Workflow

```mermaid
flowchart TD
    C([👤 Customer]) --> R[Register / Login]
    R --> V[Add Vehicle]
    V --> B[Book Service]
    B --> A([🛠️ Admin])
    A --> M[Assign Mechanic]
    M --> K([🔧 Mechanic])
    K --> S{Update Status}
    S -->|Pending| S
    S -->|In Progress| S
    S -->|Completed| BL[Admin creates Bill]
    BL --> P[Customer views bill<br/>and pays by UPI QR]
```

## 🏗️ Architecture

Three-tier web architecture:

```mermaid
flowchart LR
    U[🌐 Browser<br/>HTML5 · CSS3 · JavaScript] -->|HTTP request| D[⚙️ Django<br/>Python views · auth · business logic]
    D -->|ORM queries| DB[(🗄️ MySQL)]
    DB -->|rows| D
    D -->|rendered HTML| U
```

## 🗄️ Database Design

```mermaid
erDiagram
    CUSTOMER ||--o{ CAR : owns
    CAR ||--o{ SERVICE_BOOKING : has
    MECHANIC |o--o{ SERVICE_BOOKING : "assigned to"
    SERVICE_BOOKING ||--o| BILL : "billed by"
    CUSTOMER ||--o{ NOTIFICATION : receives

    CUSTOMER {
        int id PK
        string name
        string phone
        string email
        text address
    }
    CAR {
        int id PK
        int customer_id FK
        string car_number UK
        string brand
        string model
        int year
    }
    SERVICE_BOOKING {
        int id PK
        int car_id FK
        int mechanic_id FK
        string service_type
        date booking_date
        string status
        text description
    }
    MECHANIC {
        int id PK
        string name
        string phone
        string specialization
    }
    BILL {
        int id PK
        int booking_id FK
        decimal service_charge
        decimal parts_charge
        decimal total_amount
        string payment_status
    }
    NOTIFICATION {
        int id PK
        int customer_id FK
        string message
        datetime created_at
        bool is_read
    }
```

## 🔐 Accounts and logins

| Role | How the account is created | Login page |
|------|----------------------------|------------|
| 🛠️ Admin | Built-in permanent admin account, re-created on every `migrate` (set `ADMIN_EMAIL` / `ADMIN_PASSWORD` to change it). More via `python manage.py createsuperuser` | `/customer-login/` or `/admin/login/` (goes to `/dashboard/`) |
| 👤 Customer | Self sign-up at `/register/` | `/customer-login/` |
| 🔧 Mechanic | Admin creates a Django user in `/admin/`, then links it to a Mechanic record (the Mechanic's **User** field) | `/mechanic-login/` |

Logins stay active for one year unless the user logs out.

## 📁 Project structure

```
manage.py
smartcar/            # project settings, URLs, templates, static files
  settings.py
  urls.py
  wsgi.py            # also runs migrations on Vercel cold start
  templates/         # all HTML templates (admin/ overrides the Django admin theme)
  static/css/
service/             # main app: models, views, admin, migrations, tests
requirements.txt
vercel.json
```

## 💻 Local setup

<details open>
<summary><b>Step by step</b></summary>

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

3. Create a MySQL database (or skip this and the `DB_*` variables to use SQLite):

   ```sql
   CREATE DATABASE smart_car_service CHARACTER SET utf8mb4;
   ```

4. Copy `.env.example` to `.env` and fill in your values. Keep `DEBUG=True` for local development.

5. Run migrations (this also creates the built-in admin account):

   ```bash
   python manage.py migrate
   ```

6. Start the server and open http://127.0.0.1:8000:

   ```bash
   python manage.py runserver
   ```

</details>

## ⚙️ Environment variables

<details>
<summary><b>Show all variables</b></summary>

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes in production | Django secret key. The app refuses to start without it when `DEBUG` is off. |
| `DEBUG` | No | `True` for local development. Defaults to `False`. |
| `ALLOWED_HOSTS` | No | Comma-separated hostnames. Defaults to `127.0.0.1,localhost`. Vercel and Render hostnames are added automatically. |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | For MySQL | MySQL connection details. If neither `DB_NAME` nor `DB_HOST` is set, a local SQLite file is used. |
| `DB_ENGINE` | No | Set to `postgres` to use PostgreSQL (e.g. Supabase) instead of MySQL. The live site runs on Supabase. |
| `DB_SSL` | For hosted MySQL | `True` to connect over TLS (needed by most cloud MySQL providers). |
| `DB_SSL_CA` | No | Path to the provider's CA certificate, if it isn't signed by a public CA (e.g. Aiven's `ca.pem`). |
| `UPI_ID` | No | UPI ID that payment QR codes pay to. |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | No | Permanent admin login. Set these to override the built-in account. |

</details>

## 🧪 Running tests

```bash
python manage.py test service
```

With MySQL configured, tests need a MySQL user that can create a test database. Without it they run on SQLite.

## 🚀 Deploying to Vercel

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/chaira0724-ship-it/smart-car-service-station&env=SECRET_KEY,DB_NAME,DB_USER,DB_PASSWORD,DB_HOST,DB_PORT,DB_SSL)

1. Import the GitHub repo at https://vercel.com/new (or use the button). No build settings are needed; `vercel.json` routes every request to `smartcar/wsgi.py`.
2. Add environment variables in **Project → Settings → Environment Variables**: `SECRET_KEY`, the `DB_*` values, and `DB_SSL=True`. Leave `DEBUG` unset. Vercel's hostnames are trusted automatically; add any custom domain to `ALLOWED_HOSTS`.
3. Deploy. Static files are served by WhiteNoise straight from the source folders, so there is no `collectstatic` step.
4. Migrations run automatically when a function cold-starts, and the built-in admin account is created at the same time.
5. Without the `DB_*` variables the site still runs, but on a temporary SQLite file that is wiped on every cold start. Set the MySQL variables for real data.

The database must be reachable from the internet (Vercel functions have no fixed IP), so allow all IPs or use a cloud MySQL provider (Aiven, TiDB Cloud, etc.).

<details>
<summary><b>Deploying to Render instead</b></summary>

- **Build command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- **Start command:** `gunicorn smartcar.wsgi:application`
- Set the environment variables above in the Render dashboard, including `DB_SSL=True` for a hosted database.
- Turn on **Auto-Deploy** so each push to `main` redeploys.

Any file used with `{% static %}` must exist in `smartcar/static/`. A missing file makes the page return a 500 when `DEBUG` is off.

</details>

## 👥 Team

| Name |
|------|
| Chaitra S Sahukar |
| Rakesh D |

## 🔮 Future enhancements

Online payment gateway · SMS and email notifications · AI chatbot · GPS vehicle tracking · Spare parts inventory · Customer ratings · Service cost estimates · Advanced reports

---

<div align="center">

Made with ❤️ for the BCA V Semester project · KLE SNC

</div>
