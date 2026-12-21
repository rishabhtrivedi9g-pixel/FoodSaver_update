# 🍱 FoodSaver
### AI-Powered Food Surplus Prediction & Redistribution System

FoodSaver is an AI-powered food management system designed to reduce food waste in hostel messes by predicting leftover food quantities and facilitating the redistribution of safe surplus food to recipient organizations.

The project combines Machine Learning, REST APIs, database management, and a web dashboard to create a smarter and more sustainable food management workflow.

---

## 🎯 Problem Statement

Hostel messes often prepare food based on estimated attendance, resulting in excess food and unnecessary wastage.

FoodSaver aims to address this problem by:
- Predicting leftover food quantities using Machine Learning.
- Helping mess administrators monitor food preparation and consumption.
- Managing surplus food through a structured verification process.
- Facilitating food redistribution to recipient organizations.

---

## ✨ Key Features

- **Food Management:** Manage food items and their quantities.
- **Meal Management:** Create meal sessions and record attendance.
- **Data Analysis:** Generate datasets and perform exploratory data analysis.
- **ML Predictions:** Predict leftover food quantities using a trained regression model.
- **Prediction History:** Store and retrieve model predictions.
- **Surplus Management:** Create and manage surplus food listings.
- **Safety Verification:** Require human verification before redistribution.
- **Recipient Management:** Maintain recipient organization records.
- **Redistribution Tracking:** Track distributed quantities and remaining surplus.

---

## ⚙️ Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Frontend | React, Vite |
| API Testing | Swagger UI |

---

## 🔄 Project Workflow

1. **Data Collection:** Store hostel food items, meal sessions, attendance, and prepared quantities.
2. **Data Preparation:** Generate and prepare historical meal datasets.
3. **Exploratory Data Analysis:** Analyze food consumption and leftover patterns.
4. **Model Training:** Train a regression model to predict leftover quantities.
5. **Prediction:** Generate leftover predictions through the FastAPI backend.
6. **Surplus Creation:** Record actual leftover quantities as surplus listings.
7. **Safety Verification:** Verify food before making it available for redistribution.
8. **Redistribution:** Allocate available surplus to registered recipient organizations.
9. **Dashboard:** Monitor meals, predictions, surplus, and recipients through the frontend.

---

## 🧠 Machine Learning

FoodSaver currently uses a regression-based Machine Learning approach to predict leftover food quantities.

**Input features include:**
- Food item
- Meal type
- Day of the week
- Expected attendance
- Prepared food quantity

**Target variable:**
- Actual leftover quantity (kg)

The trained model is integrated with FastAPI to generate predictions through REST API endpoints.

**Note:** The current model is trained using synthetic data. Its performance has not yet been validated using real hostel data.

---

## 🏗️ Project Structure

```text
FoodSaver/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── db/
│   │   ├── schemas/
│   │   └── main.py
│   │
│   ├── ml/
│   │   ├── prepare_dataset.py
│   │   ├── eda.py
│   │   └── train.py
│   │
│   ├── data/
│   ├── models/
│   └── requirements.txt
│
├── src/
│   ├── App.jsx
│   ├── App.css
│   └── main.jsx
│
└── README.md
```

---

## 🚀 Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/FoodSaver.git
cd FoodSaver
```

### 2. Backend Setup

```bash
cd backend

python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your MySQL database credentials in a local `.env` file.

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

Swagger documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

After placing the React source files inside a Vite frontend project:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

---

## 🛣️ Development Roadmap

- [x] FastAPI backend development
- [x] MySQL database integration
- [x] Food and meal management
- [x] Synthetic dataset generation
- [x] Exploratory Data Analysis
- [x] Baseline ML model training
- [x] ML prediction API integration
- [x] Surplus management implementation
- [x] Recipient and redistribution implementation
- [x] Initial React dashboard
- [ ] Analytics dashboard
- [ ] Authentication and role-based access
- [ ] Comprehensive testing
- [ ] Docker integration
- [ ] Deployment
- [ ] Real-world hostel data integration and model evaluation

---

## 🌱 Future Vision

FoodSaver aims to evolve into a practical food waste management platform that helps educational institutions make data-driven food preparation decisions and build connections with organizations that can redistribute surplus food.

---

## ⚠️ Disclaimer

FoodSaver is currently an experimental prototype. Machine Learning predictions are estimates, not guarantees of actual leftover quantities or food safety. Human verification is required before food redistribution.

---

**Built with Python, Machine Learning, FastAPI, MySQL and React.**

---

## Upgrading to 1.1 (login, expiry, NGO requests)

Back up your database first. Then, inside `backend/`:

1. `pip install -r requirements.txt`
2. Add `JWT_SECRET` (32+ random characters) to `.env`. See `.env.example`.
3. `python scripts/migrate.py`
4. `python scripts/create_staff.py`
5. `uvicorn app.main:app --reload`

Tests: `pip install pytest httpx` then `python -m pytest tests`.

Listings created before this upgrade have no expiry and are treated as expired.

Railway: set the service root to `backend`, and set `DATABASE_URL`, `JWT_SECRET` and `ALLOWED_ORIGINS`.
