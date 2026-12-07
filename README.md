# School Management System

> Project #61 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A Django + SQLite school manager for a Rwandan secondary school. Track students,
teachers, classes, daily attendance and term grades from one dashboard.

## Features

- Dashboard with student, teacher, class and attendance totals
- Student registry with admission numbers, guardians and class assignment
- Teacher and classroom management
- Daily attendance sheet per class with present / absent / late statuses
- Grades per subject and term with automatic letter grades (A-F)
- Student profile with attendance summary, grades and average score
- Duplicate admission numbers and scores outside 0-100 are rejected
- Demo data seeder and an admin site for direct data inspection

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py seed
python manage.py runserver
```

Open http://127.0.0.1:8000.

## Demo data and login

`python manage.py seed` creates one teacher, three classes, twelve students,
today's attendance and term grades. It is safe to run twice. Public pages need
no login. The Django admin at `/admin/` needs your own `createsuperuser` account.

## Test

```bash
python manage.py test
```

## Structure

| Path | Purpose |
|------|---------|
| `manage.py` | Django entry point |
| `config/settings.py` | Settings and SQLite database |
| `config/urls.py` | Root URLs |
| `app/models.py` | Teacher, Classroom, Student, Attendance, Grade |
| `app/views.py` | Dashboard, CRUD and attendance sheet |
| `app/urls.py` | App routes |
| `app/tests.py` | Model and view tests |
| `app/management/commands/seed.py` | Demo data seeder |
| `templates/` | Server-rendered pages |
| `app/static/style.css` | Styling |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/school-management-system)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t school-management-system .
docker run -p 8000:8000 -e PORT=8000 school-management-system
```
