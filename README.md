# PrepFaster

PrepFaster is a UCEED-focused study guide and practice platform. It brings the official syllabus, topic lessons, practice questions, a study planner, and a timed full-length practice simulation into one responsive app.

## UCEED 2027 exam pattern

The paper is 3 hours and 300 marks. Both parts are compulsory.

| Part | Format | Questions | Time | Marks |
| --- | --- | ---: | ---: | ---: |
| A | 14 NAT, 15 MSQ, 28 MCQ | 57 | 120 min | 200 |
| B | Sketching and design aptitude | 2 | 60 min | 100 |

Part A marking: NAT +4/0; MSQ +4 with official partial marking and -1 in other attempted cases; MCQ +3/-0.71. Part B contains one 50-mark sketching prompt and one 50-mark design-aptitude prompt. PrepFaster uses practice rubrics for self-review; it does not claim to reproduce official examiner scoring.

The app's lessons and questions are original study material, not official UCEED questions. The syllabus is broad and indicative; review official notices for the current year's final details.

## Features

- UCEED-only syllabus organised around all seven Part A syllabus areas and both Part B areas, with topic lessons and resource links.
- Topic and question practice with answer explanations and UCEED marking rules.
- Two distinct, original 59-question practice papers, each following the 120-minute Part A and 60-minute Part B structure, with question palette, autosave and score review. Part B is reported as pending self-review.
- The papers alternate, with the next one available 3 days after a completed simulation; the bank repeats after both papers have been taken.
- UCEED-focused study goals, progress tracking and a knowledge-grounded mentor.
- Responsive navigation and layouts for phones, tablets and desktop browsers.
- Students can create their own account from the sign-in page; an administrator can also provision student accounts.

Official references:
- [UCEED 2027 syllabus](https://www.uceed.iitb.ac.in/2027/syllabus.html)
- [UCEED 2027 question-paper structure and previous papers](https://www.uceed.iitb.ac.in/2027/question-paper.html)
- [UCEED official website](https://www.uceed.iitb.ac.in/)

Each lesson also links to a YouTube search for relevant topic tutorials. Check the instructor and lesson details before relying on third-party material.

## Quick start

### Run the unified app

From `backend`:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python run_server.py
```

Open `http://localhost:8000`.

Create a student account from the sign-in page. Demo accounts are not created by default. For local development only, seed the demo accounts on a fresh database with:

```powershell
$env:SEED_DEMO_USERS = "true"
python run_server.py
```

Demo credentials (only when `SEED_DEMO_USERS=true`):
- Student: `student@prepfaster.com` / `student123`
- Admin: `admin@prepfaster.com` / `admin123`

Public student registration is enabled by default and limited to 20 attempts per client IP per hour. Set `ALLOW_PUBLIC_REGISTRATION=false` in `.env` to disable sign-up while retaining administrator-created student accounts.

### Public deployment

The unified server serves the built frontend and API from one service. From the repository root, build and install dependencies with:

```sh
npm --prefix frontend install
npm --prefix frontend run build
python -m pip install -r backend/requirements.txt
```

Configure the host to start `python backend/run_server.py`; it reads the host-provided `PORT`. Set these environment variables in the host's secret/configuration settings (not in Git):

- `APP_ENV=production`
- `SECRET_KEY`: generate a private key with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `PREPFASTER_DB_PATH`: an absolute path inside the host's persistent disk, for example `/var/data/prepfaster.db`.
- `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD`: credentials for the initial administrator; use a unique strong password. `BOOTSTRAP_ADMIN_NAME` is optional.
- `SEED_DEMO_USERS=false`; this is already the default and is rejected in production.
- Keep `ALLOW_PUBLIC_REGISTRATION=true` if students should sign themselves up. Sign-up is rate-limited; email ownership verification is not implemented.
- Set `TRUST_PROXY_HEADERS=true` only when the hosting provider's trusted reverse proxy overwrites `X-Forwarded-For`.
- Set `CORS_ORIGINS` to a comma-separated list of exact frontend origins only if the frontend is hosted separately; the unified same-origin deployment does not need cross-origin access.

This deployment currently uses SQLite. Run a single application instance and mount persistent storage at the configured database path; do not rely on the host's temporary filesystem. Production startup disables any existing seeded demo accounts that still use their default passwords. `.env` and SQLite database files are excluded by `.gitignore`. Do not publish the demo credentials or your production secrets.

### Run frontend and backend separately

Backend:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Project documentation

- [Architecture](docs/architecture.md)
- [Database](docs/database.md)
- [API](docs/api.md)
- [Development plan](docs/development-plan.md)
