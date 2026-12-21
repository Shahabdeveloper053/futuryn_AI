# Futuryn AI

<<<<<<< HEAD
=======
# Futuryn AI

>>>>>>> 8283b63937a84568c29ab28c85657f0659cd18bc
<div align="center">

**Discover the career that fits you.**

A student-focused career guidance platform that combines interests, skills, education, work style, and career goals to recommend relevant career paths.

Built with **Flask**, **MySQL**, and a fully explainable rule-based recommendation engine.

[Features](#features) · [Screenshots](#screenshots) · [Quick Start](#quick-start) · [How It Works](#how-it-works) · [Testing](#testing) · [Project Structure](#project-structure)

</div>

---

## Why Futuryn AI?

Choosing a career should not feel like guessing. Futuryn AI turns a student's answers into clear, ranked recommendations and explains **why** each career is a match.

Every recommendation includes:

- An overall match percentage
- Interest, skill, education, and work-style breakdowns
- A comparison of owned and required skills
- A career-specific learning roadmap
- Salary range and job outlook information

## Features

### Student Experience
- Secure account registration and login
- Five-step career assessment
- Multi-select interests and skills
- Ranked career recommendations
- Detailed career match analysis
- Personalized skill-gap identification
- Career-specific roadmap previews
- Live dashboard with assessment metrics

### Recommendation Engine
- 40% interests
- 30% current skills
- 15% education readiness
- 15% work-style and career-goal fit
- Deterministic, explainable scoring
- Database-backed career and skill weights
- No external AI API or paid service required

### Platform and Security
- Flask application factory
- Protected student routes
- Werkzeug password hashing
- Session-based authentication
- CSRF protection
- Parameterized SQL queries
- Atomic MySQL transactions
- Responsive HTML, CSS, and JavaScript interface
- Offline-friendly unit and route testing

## Screenshots

Add project screenshots here to showcase the experience:

```text
docs/screenshots/
├── landing.png
├── dashboard.png
├── assessment.png
├── results.png
└── career-detail.png
```

Then replace this section with image previews:

```markdown
![Futuryn AI Dashboard](docs/screenshots/dashboard.png)
```

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python 3, Flask 3 |
| Database | MySQL 8 or MariaDB 10.4+ |
| Frontend | HTML5, CSS3, Bootstrap 5, JavaScript |
| Templates | Jinja2 |
| Authentication | Flask sessions, Werkzeug password hashing |
| Database Driver | mysqlclient / MySQLdb |
| Configuration | python-dotenv |
| Testing | Python unittest |

## Quick Start

### Prerequisites

- Python 3.10 or newer
- MySQL 8.x or MariaDB 10.4+
- Windows PowerShell or a compatible terminal

### 1. Clone the project

```powershell
git clone <your-repository-url>
cd Futuryn_AI
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks script activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure it for your local MySQL installation:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
FLASK_DEBUG=1

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=futuryn_ai
```

> Generate a strong secret key with:
>
> ```powershell
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### 4. Start MySQL

#### XAMPP

1. Open XAMPP Control Panel.
2. Start **MySQL**.
3. Keep the default port at `3306`.
4. Use `root` with an empty password unless you configured a password.

#### MySQL Server

Start the MySQL service and verify that it accepts connections on port `3306`.

### 5. Initialize the database

```powershell
python database/init_db.py
```

The initializer creates the database, loads the normalized schema and seed data, and prints table row counts.

### 6. Run the application

```powershell
python run.py
```

Open:

- Application: http://127.0.0.1:5000/
- Health check: http://127.0.0.1:5000/health

The health endpoint reports whether Flask can connect to MySQL.

## How It Works

1. A student creates an account.
2. The assessment collects interests, skills, education level, work style, and goals.
3. The engine loads careers, scoring weights, and career skill requirements from MySQL.
4. Four dimensions produce a weighted career match score.
5. Careers are sorted by match percentage.
6. The latest assessment is saved with every answer and recommendation.
7. The user can open a career detail page to view matched skills, missing skills, and a learning roadmap.

### Scoring Formula

```text
Final Score =
  40% Interest Fit
  + 30% Skill Coverage
  + 15% Education Readiness
  + 15% Work Style and Goal Fit
```

The engine is deterministic and explainable: there are no hidden model responses or external API calls. Score weights and career requirements remain editable in MySQL.

## Database Overview

The database uses a normalized relational design with foreign-key constraints.

| Table | Purpose |
|---|---|
| `users` | Student accounts and profile information |
| `careers` | Active career catalog |
| `skills` | Master skill library |
| `career_skills` | Required skills for each career |
| `user_skills` | A user's selected current skills |
| `assessment_questions` | Assessment steps and dimensions |
| `assessment_options` | Question answers |
| `option_career_weights` | Option-to-career scoring weights |
| `assessments` | Completed assessment sessions |
| `assessment_answers` | Answers submitted in each session |
| `user_career` | Ranked career results |
| `roadmaps` | Career learning steps |
| `user_progress` | Reserved for roadmap progress tracking |

## Testing

Run the complete offline test suite:

```powershell
python -m unittest discover -s tests -v
```

The tests cover:

- Rule-based recommendation scoring
- Deterministic scoring behavior
- Skill-gap conservation
- SQL schema and seed integrity
- Registration and login
- Password hashing
- CSRF validation
- Protected routes
- Complete student assessment journey

## Project Structure

```text
Futuryn_AI/
├── app/
│   ├── routes/          # Flask blueprints and HTTP workflows
│   ├── services/        # Auth, dashboard, assessment, and scoring logic
│   ├── static/          # CSS and JavaScript assets
│   ├── templates/       # Jinja2 templates
│   ├── db.py            # MySQL connection and transaction helpers
│   ├── models.py        # Domain dataclasses
│   └── security.py      # CSRF and login protection
├── database/
│   ├── schema.sql       # Normalized MySQL schema
│   ├── seed.sql         # Careers, skills, assessments, and roadmaps
│   └── init_db.py       # Database initialization script
├── tests/
│   ├── test_engine.py
│   ├── test_routes.py
│   └── test_sql_integrity.py
├── config.py
├── requirements.txt
├── run.py
└── .env.example
```

## Routes

| Route | Access | Description |
|---|---|---|
| `/` | Public | Landing page |
| `/auth/register` | Public | Create a student account |
| `/auth/login` | Public | Sign in |
| `/auth/logout` | Authenticated | Sign out |
| `/dashboard` | Authenticated | Student dashboard |
| `/assessment` | Authenticated | Career assessment wizard |
| `/assessment/submit` | Authenticated | Submit assessment |
| `/results` | Authenticated | Ranked career results |
| `/careers/<slug>` | Authenticated | Career detail and roadmap |
| `/health` | Public | Application and database health |

## Environment and Troubleshooting

### Database connection failure

- Confirm MySQL or MariaDB is running.
- Verify `DB_HOST`, `DB_PORT`, `DB_USER`, and `DB_PASSWORD`.
- Ensure `DB_NAME=futuryn_ai`.
- Run `python database/init_db.py` again.

### Module import error

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Missing virtual environment

```powershell
py -m venv .venv
```

### Port already in use

Stop another process on port `5000`, or change the host and port in `run.py`.

## Future Enhancements

- Interactive roadmap progress tracking
- Editable student profiles
- Admin career and skill management
- Password reset and account recovery
- Additional assessment questions
- External AI chatbot integration
- Deployment-ready production configuration

## Contributing

1. Create a descriptive feature branch.
2. Make focused, well-documented changes.
3. Add or update relevant tests.
4. Run the test suite.
5. Open a pull request with screenshots or examples when UI changes are involved.

## License

Add your project's license here. For example, use an MIT, Apache 2.0, or repository-specific academic license.

---

<div align="center">

**Futuryn AI — Turn your interests and skills into a clearer career direction.**

</div>
