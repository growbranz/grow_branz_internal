# Grow Branz Internal Management System

Angular (Frontend/) + Django REST (Backend/) + PostgreSQL. See documentation/ for API and Meta notes.

## What is implemented
Backend: JWT auth with refresh, forgot/reset/change password, profile + preferences, users/roles/per-module permissions (view/create/edit/delete/export) enforced in Django,
audit logs, notifications (+ optional Celery hourly job), common/CRM/personal/marketing dashboards, CRM (leads + conversion, contacts, customers + history, quotations, invoices, payments with atomic
status updates), Personal (owner-isolated), Digital Marketing (clients, content calendar + performance, campaigns, monthly reports), PDF + Excel exports (15 reports + quotation/invoice PDFs).
Frontend: login, forgot/reset password, shell with module switcher + dark mode + notification bell, API-driven dashboards with SVG bar charts, generic CRUD pages for all four modules
(search/filter/pagination/forms/line items/export/PDF/row actions), calendar (month/week) for tasks and content, permissions editor, profile page, notifications page.

## VERIFICATION STATUS (read this)
- Backend tests: executed, 61 passing on SQLite (some tests run more than once through test-class inheritance). NOT run on PostgreSQL.
- Frontend: written but NEVER compiled, built, or tested. The specs in src/app/**/*.spec.ts have never been executed. Expect a few compile/test fixes on first run.
- Docker / docker-compose / Celery / Redis: written, never run. Email uses the console backend by default (reset links print in the backend log).
- Not done: global search box, custom (non-fixed) roles, per-record export of single quotations from the UI beyond PDF button, rate limiting on password reset, Meta publishing (see documentation/META_INTEGRATION.md).

## Run (development)
Backend:  cd Backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
          export DB_NAME=growbranz DB_USER=... DB_PASSWORD=... DB_HOST=localhost   # omit DB_NAME to use SQLite for quick local tries
          python manage.py migrate && python manage.py createsuperuser
          python manage.py shell -c "from apps.accounts.models import User; User.objects.filter(username='YOU').update(role='owner')"
          python manage.py runserver
Frontend: cd Frontend && npm install && npm start      # http://localhost:4200, proxies /api to :8000
Celery (optional): redis-server; celery -A config worker -l info; celery -A config beat -l info
Docker:   cp .env.example .env (set DB_PASSWORD, SECRET_KEY)  &&  docker compose up --build
## Tests
Backend: cd Backend && python manage.py test        Frontend: cd Frontend && npm test        Build: cd Frontend && npx ng build
## Production notes
Set DEBUG=0, a strong SECRET_KEY, ALLOWED_HOSTS, a real EMAIL_BACKEND, HTTPS. Run behind a reverse proxy; serve Django static files if you use /admin.
