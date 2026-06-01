# SupportDesk — Customer Support Ticket System

A full-featured support ticket system built with Flask + PostgreSQL, deployable to Render.com in minutes.

## Features

- **3 user roles**: Customer, Agent, Admin
- **Full ticket lifecycle**: Open → In Progress → Resolved → Closed
- **Agent dashboard** with filters (status, priority, assignment)
- **Admin analytics** with Chart.js charts (volume trend, status breakdown, priority, agent performance)
- **Internal notes** — agents can leave comments only visible to staff
- **Role-based access control** throughout

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Flask 3.0 + Flask-Login + Flask-WTF |
| Database | PostgreSQL via SQLAlchemy + Flask-Migrate |
| Hosting | Render.com (or any Python host) |
| DB UI | Neon.tech browser console |
| Frontend | Bootstrap 5 + Chart.js |

---

## Local Setup

### 1. Clone and install

```bash
git clone <your-repo>
cd support_ticket_system
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up environment

```bash
cp .env.example .env
# Edit .env with your values:
#   SECRET_KEY = some-random-string
#   DATABASE_URL = your Neon connection string
```

### 3. Set up Neon.tech database (free)

1. Go to [neon.tech](https://neon.tech) → Sign up free
2. Create a new project → Copy the **connection string**
3. Paste it as `DATABASE_URL` in `.env`
4. Make sure it ends with `?sslmode=require`

### 4. Run migrations and seed

```bash
flask db init
flask db migrate -m "initial"
flask db upgrade
flask seed          # loads 12 demo tickets + 7 users
```

### 5. Start dev server

```bash
flask run
# or
python run.py
```

Open http://localhost:5000

---

## Demo Accounts (after seeding)

| Role | Email | Password |
|---|---|---|
| Admin | admin@demo.com | admin123 |
| Agent | sarah@demo.com | agent123 |
| Agent | marcus@demo.com | agent123 |
| Customer | alice@demo.com | customer123 |

---

## Deploy to Render.com

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/yourusername/supportdesk
git push -u origin main
```

### 2. Create Render Web Service

1. Go to [render.com](https://render.com) → New → **Web Service**
2. Connect your GitHub repo
3. Configure:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn run:app`

### 3. Add environment variables in Render

Under **Environment** tab, add:

```
SECRET_KEY     = your-random-secret-key
DATABASE_URL   = postgresql://user:pass@host/db?sslmode=require
```

### 4. Run migrations on Render

In Render's **Shell** tab (or via start command once):

```bash
flask db upgrade
flask seed
flask create-admin admin@yourdomain.com "Your Name" securepassword
```

HTTPS is automatic on Render. No SSL certs, no SSH, no nginx config needed.

---

## Project Structure

```
support_ticket_system/
├── app/
│   ├── __init__.py          # App factory
│   ├── models.py            # User, Ticket, Comment + Enums
│   ├── forms.py             # WTForms
│   ├── seed.py              # Demo data
│   ├── routes/
│   │   ├── auth.py          # Login, register, logout
│   │   ├── customer.py      # Customer dashboard + tickets
│   │   ├── agent.py         # Agent dashboard + ticket management
│   │   ├── admin.py         # Analytics + agent management
│   │   └── main.py          # Root redirect
│   └── templates/
│       ├── base.html        # Sidebar layout + dark theme
│       ├── auth/            # Login, register
│       ├── customer/        # Dashboard, new ticket, view ticket
│       ├── agent/           # Dashboard, view/update tickets
│       └── admin/           # Analytics, agents, all tickets
├── run.py                   # Entry point + CLI commands
├── requirements.txt
└── .env.example
```

---

## Viewing Your Database

On **Neon.tech**:
1. Open your project → **Tables** tab to browse rows visually
2. Click **SQL Editor** to run queries:
   ```sql
   SELECT u.name, COUNT(t.id) as tickets
   FROM users u LEFT JOIN tickets t ON t.created_by_id = u.id
   GROUP BY u.name ORDER BY tickets DESC;
   ```

No terminal needed. Full browser-based UI.

---

## Recruiter-Friendly CV Description

> "Built a multi-role customer support ticket system with role-based access control (Customer / Agent / Admin), ticket lifecycle management, and a live analytics dashboard. Deployed on Render.com with PostgreSQL on Neon — zero-config HTTPS, automated CI/CD via GitHub."

---

## Next Steps (Week 2)

- [ ] Email notifications (Flask-Mail + SendGrid free tier)
- [ ] Ticket search (SQLAlchemy `ilike`)
- [ ] CSV export of ticket data
- [ ] Pagination on ticket lists
- [ ] SLA tracking (time-to-first-response)
