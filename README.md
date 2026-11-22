# Student ID Replacement Request Portal

The portal is split into independent applications:

- `frontend/`: React, Vite, Tailwind CSS, and JavaScript
- `backend/`: Django REST Framework API and SQLite database

## Run the portal locally

Open two terminals in VS Code.

**Terminal 1 — backend** (PowerShell, from `backend/`):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

During `createsuperuser`, choose the OSAS administrator's username, email, and password. The superuser receives the OSAS role. Sign in at `http://127.0.0.1:5173/`; create Department Head and Studio accounts under `/admin/` and set their role and department. Public Users can register from the sign-in screen.

**Terminal 2 — frontend** (from `frontend/`):

```powershell
npm install
npm run dev
```

Open the Vite address printed in the terminal (normally `http://127.0.0.1:5173/`). The frontend connects to `http://127.0.0.1:8000/api` by default; configure another API URL with `VITE_API_BASE_URL` in `frontend/.env`.

More setup details are in [frontend/README.md](frontend/README.md) and [backend/README.md](backend/README.md).
