# 🍱 FoodSaver

**Live demo:** https://food-saver-update.vercel.app · **API docs:** https://food-saver-xatn.onrender.com/docs

The backend runs on a free plan, so the first request can take about a minute.

**Hostel food waste prediction and redistribution system**

FoodSaver estimates how much food a hostel mess is likely to have left over, records what is actually left, and helps staff pass safe surplus to approved NGOs.

> Predictions are estimates. They never create surplus listings, and they never decide whether food is safe.

## Demo login (staff)

| Email | Password |
|---|---|
| `rishabh@staff.com` | `12345678` |

This is a public demo account. Do not enter real data.

## Features

**Mess staff**
- Manage food items and meal sessions (breakfast, lunch, dinner)
- Record prepared quantity, actual attendance and actual leftover
- Generate ML leftover predictions
- Create surplus listings with preparation and expiry times
- Verify food safety, or withdraw a listing
- Approve NGO accounts and requests, and record collections

**NGOs**
- Register and sign in (staff approval required)
- Browse verified, unexpired food
- Request quantities, cancel requests and view history

## Workflow

```
Prediction (planning only)
Actual leftover → Surplus listing → Safety check → NGO request → Staff approval → Collected
```

Request states: `pending → approved → collected`, with `rejected` and `cancelled` as other outcomes.

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy |
| Database | SQLite (local), PostgreSQL (deployed) or MySQL |
| Authentication | JWT, Argon2 password hashing |
| Machine learning | scikit-learn, pandas, NumPy |
| Frontend | React, Vite |

## Project structure

```
FoodSaver_update/
├── backend/
│   ├── app/          # API, models, schemas, authentication
│   ├── data/         # Synthetic data and plots
│   ├── ml/           # Dataset preparation, analysis, training
│   ├── models/       # Trained model and metrics
│   ├── scripts/      # Database upgrade, staff account, seeding
│   └── tests/
└── frontend/
    └── src/          # React app (staff and NGO portals)
```

## Getting started

You need Python 3.11 or newer, and Node.js 20.19+ or 22.12+.

### Backend (Windows PowerShell)

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
New-Item .env
```

On macOS or Linux, use `python3 -m venv .venv`, `source .venv/bin/activate` and `touch .env`.

Add this to `.env`:

```
DATABASE_URL=sqlite:///./foodsaver.db
JWT_SECRET=replace-with-a-random-string-of-32-or-more-characters
ALLOWED_ORIGINS=http://localhost:5173
```

For MySQL, create the database first and use `mysql+pymysql://USER:PASSWORD@localhost:3306/foodsaver`.

Then run:

```powershell
python scripts/migrate.py
python scripts/create_staff.py
python -m uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

### Frontend (second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. To use a different backend address, set `VITE_API_URL` (including `/api/v1`).

## Main API routes

All routes below start with `/api/v1`.

| Route | Access | Purpose |
|---|---|---|
| `/auth/register-ngo`, `/auth/login` | Public | Register and sign in |
| `/foods`, `/meals` | Staff | Food and meal records |
| `/predictions/meal/{id}/generate` | Staff | Create predictions |
| `/surplus` | Staff | Listings, verification, cancellation |
| `/recipients` | Staff | NGO accounts and approval |
| `/requests` | Staff | Approve, reject and record collection |
| `/ngo/listings`, `/ngo/requests` | NGO | Browse and request food |

## Machine learning

A linear regression model predicts leftover quantity in kg from food name, meal type, weekday, expected attendance and prepared quantity.

| Model (synthetic test data) | MAE (kg) | WAPE |
|---|---|---|
| Mean baseline | 1.48 | 52.07% |
| Linear regression | 1.13 | 39.73% |

The model is trained only on **synthetic data** and has not been validated on real hostel records. Foods it was not trained on are flagged with a warning.

To retrain from the included dataset, run `python ml/train.py` inside `backend/`, then restart the server.

## Tests

```bash
cd backend
pip install pytest httpx
python -m pytest tests
```

## Deployment

**Database (Neon):** create a project and copy the PostgreSQL connection string.

**Backend (Render web service):**

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python scripts/migrate.py && uvicorn app.main:app --host 0.0.0.0 --port $PORT` |

Environment variables: `DATABASE_URL`, `JWT_SECRET`, `ALLOWED_ORIGINS` (the frontend URL, no trailing slash) and `PYTHON_VERSION=3.12.7`.

**Frontend (Vercel):** set Root Directory to `frontend` and `VITE_API_URL` to `https://YOUR-BACKEND/api/v1`.

**Staff account:** run `python scripts/create_staff.py` from your computer with `DATABASE_URL` and `JWT_SECRET` set to the deployed values. The website's registration form creates NGO accounts only.

Never commit `.env`, passwords or connection strings.

## Limitations and future work

- One hostel mess only
- Quantities are in kg
- No pagination or analytics dashboard yet
- No formal database migration tool (Alembic)
- Real data collection and model evaluation are pending

## Food safety

A trained person must check all food before redistribution. This software records that decision; it does not certify that food is safe.
