# Backend

This Django API uses SQLite. Run these commands from `backend/` in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The superuser is assigned the OSAS role automatically. Use `/admin/` to create Department Head and Studio accounts and assign their roles. Public Users can register at `/api/auth/register/`.

## API routes

- `POST /api/auth/register/`, `POST /api/auth/token/`, `POST /api/auth/token/refresh/`, `GET /api/auth/me/`
- OSAS-only `GET/POST /api/auth/staff-users/` for staff account management
- `GET/POST /api/requests/`, `GET/PATCH /api/requests/<id>/`
- `POST /api/requests/<id>/department-endorse/`
- `POST /api/requests/<id>/studio-form/` after Department Head approval, to send the completed endorsement form to OSAS
- `POST /api/requests/<id>/osas-review/` with `start_review`, `approve`, `needs_correction`, or `reject`
- `POST /api/requests/<id>/studio-update/` for processing, pickup, and completion
- `GET /api/requests/<id>/form/` (download printable School ID Endorsement Letter PDF)
- `GET /api/notifications/`, `POST /api/notifications/<id>/read/`

The student first writes an explanation letter. The Department Head for that department reviews and digitally signs it in the portal. The student then sends the signed letter to OSAS to request the form. OSAS releases the form to the student; after the student completes and submits it, OSAS reviews and forwards the approved request to the ID Studio.

The first sign-in for existing OSAS superusers and all newly created staff accounts requires a password change. Choose a private password with at least 12 characters. Set `DJANGO_SECRET_KEY` in `backend/.env` (or the environment); there is no insecure built-in fallback. Changing this secret expires existing login tokens.
