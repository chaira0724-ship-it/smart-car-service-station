<!-- ============================  HEADER  ============================ -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&height=230&color=0:0f172a,50:1e3a8a,100:06b6d4&text=Smart%20Car%20Service%20Station&fontColor=ffffff&fontSize=46&fontAlignY=38&desc=Full-stack%20service%20station%20management%20%E2%80%A2%20Django&descAlignY=60&descSize=18&animation=fadeIn" alt="Smart Car Service Station" width="100%" />
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&duration=3000&pause=900&color=06B6D4&center=true&vCenter=true&width=720&lines=Customers+book+services+online;Admins+assign+mechanics+in+one+click;Mechanics+update+job+status+live;Bills+auto-calculated+%2B+UPI+QR+payments" alt="Typing animation" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white" />
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white" />
  <img src="https://img.shields.io/badge/Vercel-Ready-000000?style=for-the-badge&logo=vercel&logoColor=white" />
</p>

<p align="center">
  <img src="https://img.shields.io/github/last-commit/chaira0724-ship-it/smart-car-service-station?style=flat-square&color=06b6d4" />
  <img src="https://img.shields.io/github/repo-size/chaira0724-ship-it/smart-car-service-station?style=flat-square&color=1e3a8a" />
  <img src="https://img.shields.io/github/languages/top/chaira0724-ship-it/smart-car-service-station?style=flat-square&color=0f172a" />
  <img src="https://img.shields.io/badge/tests-10%20passing-22c55e?style=flat-square" />
  <img src="https://img.shields.io/badge/BCA-V%20Semester-f59e0b?style=flat-square" />
</p>

<p align="center">
  <a href="https://smart-car-service-station.vercel.app"><img src="https://img.shields.io/badge/%F0%9F%9A%80%20Live%20Demo-smart--car--service--station.vercel.app-06b6d4?style=for-the-badge" alt="Live demo" /></a>
</p>

<h3 align="center">👉 <a href="https://smart-car-service-station.vercel.app">Open the live site</a> 👈</h3>

<p align="center">
  <a href="#-overview"><b>Overview</b></a> ·
  <a href="#-screenshots"><b>Screenshots</b></a> ·
  <a href="#-features"><b>Features</b></a> ·
  <a href="#%EF%B8%8F-how-it-works"><b>How it works</b></a> ·
  <a href="#%EF%B8%8F-database-design"><b>Database</b></a> ·
  <a href="#-getting-started"><b>Getting started</b></a> ·
  <a href="#%EF%B8%8F-deployment"><b>Deployment</b></a> ·
  <a href="#-team"><b>Team</b></a>
</p>

<br/>

## 🧭 Overview

> **Smart Car Service Station Management System** replaces paper registers with one web platform for the whole servicing cycle: from a customer booking a slot, to a mechanic finishing the job, to the bill being paid.

<table>
<tr>
<td align="center" width="25%"><h3>3</h3><sub>user roles</sub></td>
<td align="center" width="25%"><h3>8</h3><sub>modules</sub></td>
<td align="center" width="25%"><h3>6</h3><sub>service types</sub></td>
<td align="center" width="25%"><h3>25</h3><sub>documented test cases</sub></td>
</tr>
</table>

**The problem.** Manual service stations lose time on paperwork, double-book slots, lose track of which mechanic is on which car, and make billing mistakes.

**The solution.** A centralized Django app with separate portals for **Administrators**, **Customers** and **Mechanics**, a live admin dashboard, and server-verified billing.

## 📸 Screenshots

<p align="center">
  <img src="docs/screenshots/home.png" alt="Home page" width="92%" />
  <br/><sub><b>Home page</b> · landing hero with quick actions</sub>
</p>

<table>
<tr>
<td width="50%" align="center"><img src="docs/screenshots/customer-login.png" alt="Login" /><br/><sub><b>Login</b> · customers and admin</sub></td>
<td width="50%" align="center"><img src="docs/screenshots/register.png" alt="Register" /><br/><sub><b>Registration</b> · new customer sign-up</sub></td>
</tr>
</table>

## ✨ Features

<table>
<tr>
<th width="33%">👤 Customer</th>
<th width="33%">🔧 Mechanic</th>
<th width="33%">🛠️ Administrator</th>
</tr>
<tr>
<td valign="top">

- ✅ Register & secure login
- 🚘 Add and manage vehicles
- 📅 Book a service in seconds
- 📍 Track live service status
- 🔁 Cancel or reschedule pending bookings
- 🔔 In-app notifications
- 🧾 View bills & pay via **UPI QR**
- 📍 Track the vehicle live on a map during pickup & delivery
- ⭐ Rate a completed service and leave feedback
- 👤 Edit their own profile details

</td>
<td valign="top">

- 🔐 Dedicated mechanic portal
- 📋 See only assigned jobs
- 🚗 Vehicle & service details
- 🔄 Pending → In Progress → Completed
- 🛡️ Can't reopen billed jobs

</td>
<td valign="top">

- 📊 Live dashboard with monthly stats & revenue
- 👥 Manage customers, vehicles, mechanics
- 🧑‍🔧 Assign mechanics to bookings
- 💰 Billing: **Total = Service + Parts**, verified on the server
- ⚙️ Full Django admin at `/admin/`

</td>
</tr>
</table>

<details>
<summary><b>🔐 Role access matrix</b></summary>
<br/>

| Capability | Customer | Mechanic | Admin |
|---|:---:|:---:|:---:|
| Register / log in | ✅ | ✅ | ✅ |
| Add vehicles | ✅ | | ✅ |
| Book / cancel / reschedule | ✅ | | ✅ |
| Update service status | | ✅ | ✅ |
| Assign mechanics | | | ✅ |
| Create & edit bills | | | ✅ |
| View own bills, pay by UPI | ✅ | | |
| Dashboard & reports | | | ✅ |

</details>

## 🛠️ Tech stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,django,html,css,js,mysql,postgres,supabase,vercel,git,github,vscode&perline=12" alt="Tech stack" />
</p>

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, CSS3, JavaScript (auto bill totals, interactive forms) |
| **Backend** | Python 3.12+, Django 6.1 (auth, ORM, admin, routing) |
| **Database** | MySQL (PyMySQL) or PostgreSQL on Supabase (psycopg 3) |
| **Static files** | WhiteNoise |
| **Payments** | `qrcode` + Pillow for UPI QR codes |
| **Hosting** | Vercel (serverless) or Render (Gunicorn) |

## ⚙️ How it works

### Service lifecycle

```mermaid
flowchart LR
    A([👤 Customer]):::c --> B[Register / Login]
    B --> C[Add Vehicle]
    C --> D[Book Service]
    D --> E([🛠️ Admin]):::a
    E --> F[Assign Mechanic]
    F --> G([🔧 Mechanic]):::m
    G --> H{Status}
    H -->|In Progress| H
    H -->|Completed| I[🧾 Admin creates bill]
    I --> J[💳 Customer pays via UPI QR]

    classDef c fill:#06b6d4,stroke:#0e7490,color:#fff
    classDef a fill:#1e3a8a,stroke:#1e40af,color:#fff
    classDef m fill:#f59e0b,stroke:#b45309,color:#fff
```

### Booking sequence

```mermaid
sequenceDiagram
    autonumber
    actor C as Customer
    participant S as Django app
    participant D as Database
    actor A as Admin
    actor M as Mechanic

    C->>S: Book service (car, type, date)
    S->>D: Save booking (Pending)
    A->>S: Assign mechanic
    S->>D: Update booking
    S-->>C: 🔔 Notification
    M->>S: Mark In Progress / Completed
    S->>D: Update status
    S-->>C: 🔔 Status changed
    A->>S: Create bill (service + parts)
    S->>D: Total calculated on server
    C->>S: View bill → UPI QR
```

### Three-tier architecture

```mermaid
flowchart TB
    subgraph P[🖥️ Presentation layer]
      UI[HTML5 · CSS3 · JavaScript]
    end
    subgraph L[⚙️ Application layer]
      DJ[Django views · auth · business rules]
    end
    subgraph DB[🗄️ Database layer]
      SQL[(MySQL / PostgreSQL)]
    end
    UI <-->|HTTP| DJ
    DJ <-->|ORM| SQL
```

## 🗄️ Database design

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

## 📁 Project structure

```text
smart-car-service-station/
├── manage.py
├── requirements.txt
├── vercel.json               # Vercel routing → smartcar/wsgi.py
├── smartcar/                 # project config
│   ├── settings.py           # MySQL / PostgreSQL / SQLite selection
│   ├── urls.py
│   ├── wsgi.py               # runs migrations on Vercel cold start
│   ├── templates/            # all pages (+ admin theme override)
│   └── static/css/
├── service/                  # main app
│   ├── models.py             # Customer, Car, ServiceBooking, Mechanic, Bill, Notification
│   ├── views.py              # customer, mechanic and admin views
│   ├── admin.py
│   ├── apps.py               # seeds the permanent admin account
│   ├── migrations/
│   └── tests.py
└── docs/screenshots/
```

## 🚀 Getting started

<details open>
<summary><b>Run it locally in 5 steps</b></summary>
<br/>

```bash
# 1. Clone
git clone https://github.com/chaira0724-ship-it/smart-car-service-station.git
cd smart-car-service-station

# 2. Virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

# 3. Dependencies
pip install -r requirements.txt

# 4. Config: copy .env.example to .env (keep DEBUG=True locally)
#    No DB_* values?  → it runs on a local SQLite file automatically.

# 5. Database + server
python manage.py migrate
python manage.py runserver
```

Open **http://127.0.0.1:8000** 🎉

</details>

### 🔑 Accounts

| Role | How the account is created | Login page |
|---|---|---|
| 🛠️ Admin | Built-in permanent account, re-created on every `migrate` (change it with `ADMIN_EMAIL` / `ADMIN_PASSWORD`). Add more with `python manage.py createsuperuser` | `/admin-login/` or `/customer-login/` |
| 👤 Customer | Self sign-up at `/register/`, plus one built-in demo customer (`CUSTOMER_EMAIL` / `CUSTOMER_PASSWORD`) | `/customer-login/` (email + password) |
| 🔧 Mechanic | Admin creates a user in `/admin/` and links it to a Mechanic record | `/mechanic-login/` |

Sessions last one year unless the user logs out.

<details>
<summary><b>⚙️ Environment variables</b></summary>
<br/>

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | In production | Django secret key. The app refuses to start without it when `DEBUG` is off. |
| `DEBUG` | No | `True` for local development. Defaults to `False`. |
| `ALLOWED_HOSTS` | No | Comma-separated hostnames. Vercel and Render hosts are added automatically. |
| `DB_ENGINE` | No | `postgres` for PostgreSQL (Supabase). Leave unset for MySQL. |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | For a real DB | Connection details. If neither `DB_NAME` nor `DB_HOST` is set, SQLite is used. |
| `DB_SSL`, `DB_SSL_CA` | Hosted MySQL | TLS for cloud MySQL (Aiven, TiDB). |
| `UPI_ID` | No | UPI ID that payment QR codes pay to. |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | No | Override the built-in admin account. |
| `CUSTOMER_EMAIL`, `CUSTOMER_PASSWORD` | No | Override the built-in demo customer. |

</details>

### 🧪 Tests

```bash
python manage.py test service
```

Covers static files, public pages, registration rules, server-side bill totals, status rules, the permanent admin login, email validation and duplicate car numbers.

## ☁️ Deployment

### Vercel

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/chaira0724-ship-it/smart-car-service-station&env=SECRET_KEY,DB_ENGINE,DB_NAME,DB_USER,DB_PASSWORD,DB_HOST,DB_PORT)

1. Import the repo on Vercel (or click the button). No build settings needed.
2. Add the environment variables (**Settings → Environment Variables → Import .env** accepts a whole file).
3. Deploy. Migrations and the admin account are created automatically on first start.

> ⚠️ Without `DB_*` variables the site runs on a temporary SQLite file that resets on every cold start. Point it at MySQL or Supabase for real data.

<details>
<summary><b>Render (alternative)</b></summary>
<br/>

- **Build:** `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- **Start:** `gunicorn smartcar.wsgi:application`
- Add the same environment variables in the Render dashboard.

</details>

## 🔮 Roadmap

- [x] Customer, mechanic and admin portals
- [x] Mechanic assignment & live status tracking
- [x] Billing with server-verified totals
- [x] UPI QR payments & in-app notifications
- [x] GPS pickup & delivery tracking
- [x] Customer ratings & feedback
- [ ] Online payment gateway (cards, net banking)
- [ ] SMS & email notifications
- [ ] AI chatbot for customer queries
- [ ] Spare parts inventory
- [ ] Cost estimates and advanced analytics

## 👥 Team

<table align="center">
<tr>
<td align="center" width="220">
  <img src="https://ui-avatars.com/api/?name=Chaitra+S+Sahukar&size=110&background=1e3a8a&color=fff&rounded=true&bold=true" alt="Chaitra S Sahukar" /><br/>
  <b>Chaitra S Sahukar</b>
</td>
<td align="center" width="220">
  <img src="https://ui-avatars.com/api/?name=Rakesh+D&size=110&background=06b6d4&color=fff&rounded=true&bold=true" alt="Rakesh D" /><br/>
  <b>Rakesh D</b>
</td>
</tr>
</table>

<p align="center"><sub>BCA V Semester Project · KLE SNC</sub></p>

<!-- ============================  FOOTER  ============================ -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&height=120&section=footer&color=0:06b6d4,50:1e3a8a,100:0f172a" width="100%" />
</p>
