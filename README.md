# 🛡️ GRC Compliance Management System

A full-stack **Governance, Risk & Compliance (GRC)** web application built with
**Python + Streamlit**, designed to help security and compliance teams manage
adherence to **ISO 27001, SOC 2, PCI DSS, and NIST CSF**.

> Built as a professional, resume/portfolio-ready project demonstrating full
> stack Python development, relational database design, RBAC security, and
> data visualization for a real-world GRC use case.

---

## 📸 Screenshots

> Add your own screenshots here after running the app locally.

| Dashboard | Risk Register | Gap Analysis |
|---|---|---|
| `assets/screenshot_dashboard.png` | `assets/screenshot_risk.png` | `assets/screenshot_gap.png` |

---

## ✨ Features

- 🔐 **Secure login** with role-based access control (Admin / Auditor / Employee)
- 📊 **Executive dashboard** with KPIs and Plotly visualizations (pie, bar,
  heatmap, gauge, trend charts)
- ✅ **Compliance checklist** — full CRUD, search, filter, CSV export, across
  ISO 27001 / SOC 2 / PCI DSS / NIST CSF
- ⚠️ **Risk register** with automatic risk scoring (`Likelihood × Impact`) and
  color-coded severity (High / Medium / Low)
- 📁 **Evidence management** — upload PDF / Word / Excel / images, linked to
  controls, with validation and metadata tracking
- 🔍 **Audit management** — create audits, track findings (open / closed /
  critical)
- 📈 **Gap analysis** — compare implementation against a selected framework,
  see completion %, and get actionable recommendations
- 🎯 **Compliance score** — automatic scoring, gauge chart, progress bar, and
  compliance badge
- 🤖 **Bonus ML feature** — lightweight linear-regression forecast of future
  compliance score trend
- 📄 **Reports** — downloadable CSV reports (Compliance, Risk, Audit, Gap
  Analysis)
- 🔎 **Global search** across controls, risks, audits, owners, and status
- 🔔 **Notifications** — review dates approaching, upcoming audits, missing
  evidence, high risk alerts
- 🔒 **Security** — salted password hashing, parameterized queries via
  SQLAlchemy ORM, RBAC guard clauses, file upload validation, session
  management

---

## 🏗️ Architecture

```
                     ┌─────────────────────────┐
                     │        Browser           │
                     │   (Streamlit Frontend)   │
                     └────────────┬─────────────┘
                                  │
                     ┌────────────▼─────────────┐
                     │        app.py             │
                     │  (Login / Session / RBAC) │
                     └────────────┬─────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
┌───────▼────────┐      ┌─────────▼─────────┐     ┌─────────▼─────────┐
│  pages/*.py     │      │   components/*.py  │     │     utils.py       │
│ (Dashboard,     │◄────►│ (sidebar, charts,   │     │ (scoring, CSV,     │
│  Checklist,     │      │  metric cards)      │     │  file validation,  │
│  Risk, Audit…)  │      └────────────────────┘     │  notifications)    │
└───────┬────────┘                                   └─────────┬─────────┘
        │                                                       │
        └───────────────────────┬───────────────────────────────┘
                                 │
                     ┌───────────▼────────────┐
                     │      database.py        │
                     │  (SQLAlchemy Engine /    │
                     │   Session Factory)       │
                     └───────────┬────────────┘
                                 │
                     ┌───────────▼────────────┐
                     │  SQLite (default) /      │
                     │  PostgreSQL (production)  │
                     └───────────────────────┘
```

---

## 🗄️ Database Schema (ER Diagram)

```
 frameworks 1───* controls 1───* evidence
     │                │
     │                └───────────────────┐
     │                                    │
     └───* audits 1───* findings          │
                                          │
 users (independent, RBAC)     notifications (independent, system generated)
                                          │
 risks (independent risk register) ──────┘ (referenced conceptually via
                                             notifications, no FK required)
```

**Tables**

| Table | Purpose |
|---|---|
| `users` | Application accounts, roles, hashed credentials |
| `frameworks` | ISO 27001, SOC 2, PCI DSS, NIST CSF metadata |
| `controls` | Compliance checklist items, linked to a framework |
| `risks` | Risk register entries with auto-calculated score |
| `audits` | Audit engagements, linked to a framework |
| `findings` | Findings tied to a specific audit |
| `evidence` | Uploaded files linked to a control |
| `notifications` | System-generated alerts |

Full raw SQL is available in [`sql/schema.sql`](sql/schema.sql).

---

## 🔄 Application Flow

```
Login ──► RBAC check ──► Dashboard
                             │
      ┌──────────────────────┼───────────────────────────┐
      ▼                      ▼                            ▼
Compliance Checklist   Risk Register                Audit Management
      │                      │                            │
      ▼                      ▼                            ▼
Evidence Management     Gap Analysis                Compliance Score
      │                      │                            │
      └──────────────────────┴──────────────┬─────────────┘
                                             ▼
                                   Reports / Search / Notifications
```

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Frontend / UI | Streamlit (multi-page app) |
| ORM | SQLAlchemy |
| Database | SQLite (default) / PostgreSQL (production) |
| Data processing | Pandas |
| Visualization | Plotly |
| Forecasting (bonus) | NumPy linear regression |
| Security | Hashlib (salted SHA-256), RBAC, parameterized queries |

---

## 📁 Folder Structure

```
grc-compliance-system/
├── app.py                      # Main entry point (login + home)
├── database.py                 # SQLAlchemy engine/session management
├── models.py                   # ORM models (users, controls, risks, ...)
├── auth.py                     # Authentication & RBAC
├── utils.py                    # Scoring, CSV export, file validation, notifications
├── seed_data.py                # Populates demo/sample data
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Compliance_Checklist.py
│   ├── 3_Risk_Register.py
│   ├── 4_Evidence_Management.py
│   ├── 5_Audit_Management.py
│   ├── 6_Gap_Analysis.py
│   ├── 7_Compliance_Score.py
│   ├── 8_Reports.py
│   ├── 9_Search.py
│   └── 10_Notifications.py
├── components/
│   ├── sidebar.py
│   ├── theme.py
│   ├── charts.py
│   └── metrics_cards.py
├── sql/
│   └── schema.sql
├── uploads/                    # Evidence files stored here
├── reports/                    # Generated reports (if saved to disk)
├── assets/                     # Screenshots / static assets
├── requirements.txt
└── README.md
```

---

## 🚀 Installation Guide

> ⚠️ **Before you start:** unzip the project first, then make sure your
> terminal is open **inside the folder that directly contains `app.py`**
> (not a parent folder, not a zip file). Run `dir` (Windows) or `ls`
> (Mac/Linux) at any point to confirm — you should see `app.py`,
> `requirements.txt`, and `seed_data.py` listed.

### 1. Open a terminal in the project folder
```bash
cd path/to/grc-compliance-system
```

### 2. Create a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```
If PowerShell blocks the activation script with an "execution policy" error, run this once, then try activating again:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Mac / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Once active, your prompt will show `(venv)` at the start of the line. **Every dependency and command below must be run with this venv active** — if you close and reopen your terminal, re-activate it before continuing.

### 3. Install dependencies
```bash
pip install -r requirements.txt
```
> If `psycopg2-binary` fails to install (common on very new Python versions like 3.13+), open `requirements.txt` and delete that line, then re-run the command. This project runs fine on SQLite without it — `psycopg2` is only needed for the optional PostgreSQL deployment option below.

### 4. Initialize and seed the database
```bash
python seed_data.py
```
This creates a local SQLite database file and loads demo users, frameworks, controls, risks, and audits.

### 5. Run the application
```bash
streamlit run app.py
```
Then open the URL shown in the terminal (typically `http://localhost:8501`).

### 🔑 Demo Credentials
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin@123` |
| Auditor | `auditor` | `Auditor@123` |
| Employee | `employee` | `Employee@123` |

> ⚠️ Change these credentials before any real-world or public deployment.

---

## 🛠️ Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `Could not open requirements file` / `can't open file 'app.py'` | Your terminal isn't inside the project folder | Run `dir`/`ls`, then `cd` into the folder that directly contains `app.py` |
| `streamlit is not recognized` / `command not found` | Virtual environment isn't active in this terminal session | Re-run the activation command from Step 2 (needed every time you open a new terminal) |
| `venv\Scripts\Activate.ps1 could not be loaded` | No `venv` folder exists yet in the current directory, or it was created elsewhere | Run `python -m venv venv` from inside the project folder first |
| `running scripts is disabled on this system` | PowerShell's execution policy blocks the activation script | Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once |
| `Invalid username or password` on login | Database wasn't seeded | Run `python seed_data.py` before starting the app |
| Sidebar text looks garbled/corrupted | A zip tool mangled non-ASCII characters during extraction | Not an issue in this version — page filenames no longer use emoji. If it recurs, extract with `Expand-Archive` (PowerShell) or 7-Zip instead of the default Windows extractor |
| `psycopg2-binary` fails during `pip install` | No prebuilt wheel for your Python version | Remove that line from `requirements.txt` — it's optional (only needed for PostgreSQL) |

---

## ☁️ Deployment Guide

### Option A — Streamlit Community Cloud
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repo.
3. Set the main file to `app.py`.
4. (Optional) Add a `DATABASE_URL` secret to use PostgreSQL instead of SQLite.

### Option B — Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```
```bash
docker build -t grc-compliance-system .
docker run -p 8501:8501 grc-compliance-system
```

### Option C — Production with PostgreSQL
```bash
export DATABASE_URL="postgresql+psycopg2://user:password@host:5432/grc_db"
python seed_data.py       # creates tables + seed data in Postgres
streamlit run app.py
```

---

## 🔒 Security Notes

- Passwords are salted and hashed (SHA-256) before storage — never stored
  in plain text.
- All database access goes through the SQLAlchemy ORM, which uses
  parameterized queries and eliminates raw SQL injection risk.
- File uploads are validated for extension and size before being written
  to disk.
- Role-Based Access Control (RBAC) guard clauses (`require_login`,
  `require_permission`) protect every page and sensitive action.
- Session state is scoped to the browser session only.

For production hardening, consider swapping the password hashing scheme
for `bcrypt`/`argon2`, adding HTTPS termination, and enabling audit
logging at the infrastructure level.

---

## 🗺️ Roadmap Ideas

- Multi-tenant organization support
- Email/SMS notification delivery
- Integration with cloud security posture tools (AWS Config, Azure
  Policy) for automated evidence collection
- More advanced ML models (e.g., anomaly detection on risk trends)
- REST API layer (FastAPI) for third-party integrations

---

## 📄 License

This project is provided as-is for educational and portfolio purposes.
