# Credit Risk Predictor
<div align="center">
  <img src="frontend/public/logo.svg" alt="RiskLens Logo" width="64" height="64" />
  <h1>RiskLens — Credit Risk Predictor</h1>
  <p>
    An end-to-end machine learning web application that predicts loan default probability,
    computes a 300–900 credit score, and assigns a risk rating in real time.
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/FastAPI-0.136-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=black" alt="React + Vite" />
    <img src="https://img.shields.io/badge/scikit--learn-1.7-F7931E?logo=scikitlearn&logoColor=white" alt="scikit-learn" />
    <img src="https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel&logoColor=white" alt="Vercel" />
  </p>
</div>

---

## Overview

**RiskLens** pairs a **FastAPI** ML inference backend with a dark-themed **React + Vite** multi-step assessment interface (*Personal → Financial → Credit History → Loan Details*). Given borrower profile and loan parameters, the API engineers key risk ratios, runs inference against a serialized model + scaler artifact (`credit_risk.joblib`), maps the log-odds (logit) to a **300–900** credit score, and returns a risk tier.

LIVE DEMO:-https://credit-risk-predictor-9.onrender.com/
---

## Model Performance

| Metric | Score |
| :--- | :---: |
| **AUC-ROC** | `0.9834` (98.34%) |
| **Gini Coefficient** | `0.9668` |
| **F1 Score (weighted)** | `0.96` |
| **Precision** | `99%` |
| **Recall** | `93%` |

---

## Features

- **Real-time default prediction** via a validated FastAPI REST API (`POST /predict_credit_risk`)
- **Automated feature engineering**: computes `loan_to_income`, `delinquent_ratio`, and `avg_dpd_per_delinquency` on the server
- **Score calibration**: converts predicted probability into log-odds (clipped to `[-10, 10]`) and scales it onto a **300–900** credit score
- **Risk tier classification**:
  - **Excellent**: `> 750`
  - **Good**: `651 – 750`
  - **Average**: `501 – 650`
  - **Poor**: `300 – 500`
- **Multi-step UI** with input validation and responsive dark + amber design
- **Interactive API docs** auto-generated at `/docs` (Swagger UI)

---

## Project Structure

```text
Credit-Risk-Predictor/
├── Backend/
│   ├── Credit_Default_ML_Model_Documented.ipynb   # EDA, feature engineering & model training
│   ├── credit_risk.joblib                         # Saved model, scaler, features & columns
│   ├── main.py                                    # FastAPI app, schemas, CORS & endpoints
│   ├── prediction_helper.py                       # Preprocessing, scoring & rating logic
│   ├── requirements.txt                           # Python dependencies
│   └── runtime.txt                                # Deployment Python runtime
├── frontend/
│   ├── public/
│   │   └── logo.svg                               # RiskLens brand mark & favicon
│   ├── src/
│   │   └── App.jsx                                # Landing page & 4-step risk wizard
│   ├── index.html
│   ├── package.json
│   ├── vercel.json                                # Vercel deployment configuration
│   └── vite.config.js
├── .gitignore
└── README.md
```

> **Note:** Raw CSV datasets (`bureau_data.csv`, `customers.csv`, `loans.csv`) and local environment files (`.env`, `venv/`, `node_modules/`) are excluded via `.gitignore`.

---

## Tech Stack

- **Backend & ML:** Python, FastAPI, Uvicorn, Pydantic v2, NumPy, Pandas, Joblib, scikit-learn, XGBoost
- **Frontend:** React, Vite, JavaScript (ES6+), CSS
- **Tooling & Deployment:** Git, GitHub, Vercel (frontend)

---

## API Reference

### `GET /`
Health check endpoint.
```json
{
  "status": "ok",
  "message": "Credit Risk Predictor API is running"
}
```

### `GET /model_status`
Confirms that the serialized model artifact loaded at startup.
```json
{
  "model": "credit_risk",
  "status": "loaded"
}
```

### `POST /predict_credit_risk`
Predicts default probability, credit score, and rating.

**Request Body**
```json
{
  "age": 32,
  "income": 850000,
  "loan_amount": 300000,
  "loan_tenure_months": 36,
  "credit_utilization_ratio": 35,
  "total_loan_months": 48,
  "delinquent_months": 2,
  "total_dpd": 30,
  "num_open_accounts": 3,
  "residence_type": "Owned",
  "loan_purpose": "Personal",
  "loan_type": "Unsecured"
}
```

**Response (`200 OK`)**
```json
{
  "default_probability": 0.0421,
  "credit_score": 706,
  "rating": "Good"
}
```

---

## Getting Started Locally

### Prerequisites
- Python **3.10 – 3.13** (recommended: `3.11`)
- Node.js **18+** and `npm`

### 1. Clone the repository
```bash
git clone https://github.com/aayushmansingh051/Credit-Risk-Predictor.git
cd Credit-Risk-Predictor
```

### 2. Run the Backend (FastAPI)
```bash
cd Backend
python -m venv venv
```
Activate the virtual environment:
- **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source venv/bin/activate`

Install dependencies and start the server:
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
- API root: `http://127.0.0.1:8000/`
- Swagger UI: `http://127.0.0.1:8000/docs`

### 3. Run the Frontend (React + Vite)
Open a second terminal:
```bash
cd frontend
npm install
```
Create `frontend/.env`:
```env
VITE_API_URL=http://127.0.0.1:8000
```
Start the dev server:
```bash
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## Environment Variables

| Location | Variable | Description | Example |
| :--- | :--- | :--- | :--- |
| `frontend/.env` | `VITE_API_URL` | Base URL of the FastAPI backend (no trailing slash) | `http://127.0.0.1:8000` |

> When deploying to Vercel, add `VITE_API_URL` under **Project Settings → Environment Variables** pointing to your live backend URL, and add your production Vercel domain to `allow_origins` in `Backend/main.py`.

---

## Disclaimer

This project is built for educational and portfolio purposes only and should not be used as the sole basis for real-world lending or financial decisions.

---

## Author

**Aayushman Singh** — [@aayushmansingh051](https://github.com/aayushmansingh051)
