# Futuryn AI — AI-Powered Career Guidance Platform

University Final Year Project (**Kohat University of Science & Technology — Institute of Computing**)  
**Mid-Term Defense Target:** December 22, 2026 (**2 core modules working end-to-end, ~25% genuine implementation**)

## Approved Technology Stack
- **Frontend:** HTML5, CSS3, JavaScript (ES6), Bootstrap 5, Bootstrap Icons
- **Backend:** Python 3.13 + Flask 3.1 (`mysqlclient` / `MySQLdb`, Werkzeug password hashing, session CSRF tokens)
- **Database:** MySQL 8.x (or MariaDB 10.4+ via XAMPP)
- **Recommendation Engine:** Deterministic Rule-Based Career Recommendation Engine (`40%` Interests + `30%` Skills + `15%` Education + `15%` Work Style & Goal — weights stored in MySQL)
- **Testing:** Python `unittest` (12 automated tests covering SQL integrity, scoring engine, auth, CSRF, and full student journey)
- **Future Phase (Final Defense):** External AI API Chatbot, Interactive Roadmap Progress Tracking, Profile Editing, Admin CRUD

---

## Completed Mid-Term Project Structure
```text
fyppp/
├── .env.example                     # Copy to .env (never commit .env)
├── .gitignore
├── requirements.txt
├── config.py                        # Environment-based Flask & MySQL config
├── run.py                           # Flask entry point
├── database/
│   ├── schema.sql                   # Normalized 13-table MySQL schema
│   ├── seed.sql                     # 8 careers, 32 skills, weights, 40 roadmap steps
│   └── init_db.py                   # One-command quote-aware DB initializer
├── app/
│   ├── __init__.py                  # App factory, blueprints, CSRF helper, /health
│   ├── db.py                        # DatabaseManager (parameterized SQL + transactions)
│   ├── models.py                    # Domain dataclasses
│   ├── security.py                  # CSRF token helpers & @login_required guard
│   ├── services/
│   │   ├── auth_service.py          # Registration, password hashing, login
│   │   ├── dashboard_service.py     # Real MySQL dashboard KPI queries
│   │   ├── recommendation_engine.py # Weighted rule-based scoring + skill gap
│   │   └── assessment_service.py    # Wizard loader, atomic save, results & details
│   ├── routes/
│   │   ├── main_routes.py           # / (Landing), /dashboard
│   │   ├── auth_routes.py           # /auth/register, /auth/login, /auth/logout
│   │   └── assessment_routes.py     # /assessment, /assessment/submit, /results, /careers/<slug>
│   ├── templates/
│   │   ├── public_base.html, base.html
│   │   ├── landing.html, dashboard.html
│   │   ├── auth/register.html, auth/login.html
│   │   └── assessment.html, results.html, career_detail.html
│   └── static/
│       ├── css/style.css            # Futuryn AI Navy/Blue responsive theme
│       └── js/main.js, assessment.js
└── tests/
    ├── seed_loader.py               # Parses real database/seed.sql for tests
    ├── test_sql_integrity.py        # Schema/seed cross-reference & quote checks
    ├── test_engine.py               # Rule-based engine unit tests
    └── test_routes.py               # Auth, CSRF, and end-to-end route tests
```

---

## Exact Setup & Run Commands (Windows PowerShell in VS Code)

### 1. Start MySQL Server
- **Option A (MySQL Server 8.0):** Run `C:\Program Files (x86)\MySQL\MySQL Installer for Windows\MySQLInstallerLauncher.exe` to install/configure MySQL Server on port `3306`.
- **Option B (XAMPP):** Open XAMPP Control Panel and start **MySQL** (`root`, blank password by default).

### 2. Configure `.env`
```powershell
Copy-Item .env.example .env
```
Open `.env` in VS Code and set `DB_PASSWORD` and a strong random `SECRET_KEY`.

### 3. Initialize the Database
```powershell
python database/init_db.py
```

### 4. Run Automated Tests (Works Offline Without MySQL)
```powershell
python -m unittest discover -s tests -v
```

### 5. Run the Application
```powershell
python run.py
```
Open `http://127.0.0.1:5000/` (and `http://127.0.0.1:5000/health` to confirm `"database": "connected"`).

---

## Git Branch & Team Contribution Plan (KUST Requirement)
Every group member must push commits from **their own GitHub account**:
- `feat/db-auth`: `database/*`, `app/db.py`, `app/security.py`, `app/services/auth_service.py`, `app/routes/auth_routes.py`
- `feat/engine-assessment`: `app/services/recommendation_engine.py`, `app/services/assessment_service.py`, `app/routes/assessment_routes.py`, `tests/test_engine.py`
- `feat/ui-frontend`: `app/static/*`, `app/templates/*`, `tests/test_routes.py`
