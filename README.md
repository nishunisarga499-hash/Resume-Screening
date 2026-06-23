# AI Resume Screening System

A production-ready full-stack web application for AI-powered resume screening, job matching, and recruitment management.

## Features

- **Authentication**: Registration, login, logout, password reset, role-based access (Candidate, Recruiter, Admin)
- **Candidate Module**: Dashboard, profile, resume upload/versioning, ATS scoring, job recommendations, applications, chatbot
- **Recruiter Module**: Dashboard, company profile, job CRUD, applicant ranking, skill filtering, interview scheduling, PDF/CSV reports
- **Admin Module**: User/skill/job management, analytics dashboard, notification management
- **NLP Engine**: Resume parsing (PDF/DOCX), TF-IDF matching, ATS scoring, job recommendations
- **API**: REST API with JWT auth and Swagger docs at `/api/docs/`
- **Async**: Celery + Redis for resume parsing and notifications (with synchronous fallback)

## Tech Stack

- Django 5, Django REST Framework, SQLite
- Bootstrap 5, Chart.js
- scikit-learn, NLTK, pdfplumber, python-docx
- Celery, Redis, Docker

## Quick Start

### Local Setup

```bash
cd resume_screening_system
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

pip install -r requirements.txt
cp .env.example .env         # or copy manually on Windows

python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**

### Seed Data Credentials

| Role | Username | Password |
|------|----------|----------|
| Recruiter | recruiter1, recruiter2 | recruiter123 |
| Candidate | alice_dev, bob_coder, etc. | candidate123 |

### Docker

```bash
docker-compose up --build
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py seed_data
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/register/` | POST | User registration |
| `/api/login/` | POST | JWT login (returns access/refresh tokens) |
| `/api/jobs/` | GET/POST | List/create jobs |
| `/api/jobs/<id>/` | GET/PUT/PATCH/DELETE | Job detail |
| `/api/applications/` | GET/POST | Applications |
| `/api/resume/upload/` | POST | Upload resume (multipart) |
| `/api/chatbot/` | POST | Career advice chatbot |
| `/api/notifications/` | GET/PATCH | Notifications |
| `/api/docs/` | GET | Swagger documentation |

## Match Score Formula

```
Match Score = (Skill Match × 0.40) + (Resume Similarity × 0.30)
            + (Experience Match × 0.20) + (ATS Score × 0.10)
```

## Running Tests

```bash
pytest
```

## Project Structure

```
resume_screening_system/
├── ai_engine/           # NLP: parser, matcher, recommender, ATS scorer
├── apps/
│   ├── users/           # Custom User model
│   ├── candidates/      # Profiles, resumes, Celery tasks
│   ├── recruiters/      # Company, reports
│   ├── jobs/            # Skills, jobs
│   ├── applications/    # Applications, scoring
│   ├── notifications/   # Notifications
│   ├── interviews/      # Interview scheduling
│   ├── api/             # REST API
│   └── web/             # Frontend views & templates
├── core/                # Django settings, URLs, Celery
├── templates/           # Bootstrap 5 templates
├── static/              # CSS, JS
└── tests/               # Unit, API, NLP tests
```

## Celery (Optional)

Start Redis, then:

```bash
celery -A core worker -l info
celery -A core beat -l info
```

If Redis is unavailable, tasks run synchronously as a fallback.

## License

MIT
