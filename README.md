# Nexora

AI-first CRM (SaaS) for small and medium businesses in Egypt and the Arab region:
clinics, real estate, training centers, sales teams.

```
backend/    Django 6 + DRF + JWT API  (Phase 0 done)
frontend/   React app                 (Phase 1)
docs/       vision, roadmap, API
```

## Run the backend

**Docker (PostgreSQL):**
```bash
docker compose up --build
# API:  http://localhost:8000/api/v1/health/
# Docs: http://localhost:8000/api/docs/
```

**Local (SQLite):**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then set SECRET_KEY if you like
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Tests
```bash
cd backend
DJANGO_ENV=testing python manage.py test          # Windows PowerShell: $env:DJANGO_ENV="testing"; python manage.py test
```
