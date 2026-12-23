from pathlib import Path
import joblib
import numpy as np
import pandas as pd

# ==========================================
# 1. LOAD THE TRAINED ML MODEL
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "credit_risk.joblib"  # Inside Backend/

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")

model_data = joblib.load(MODEL_PATH)

REQUIRED_KEYS = {"model", "scaler", "features", "cols_to_scale"}
missing_keys = REQUIRED_KEYS - model_data.keys()
if missing_keys:
    raise KeyError(f"Model artifact is missing required keys: {sorted(missing_keys)}")

model = model_data["model"]
scaler = model_data["scaler"]
features = model_data["features"]
cols_to_scale = model_data["cols_to_scale"]

LOGIT_MIN = -10.0
LOGIT_MAX = 10.0


# ==========================================
# 2. PREPARE INPUT DATA
# ==========================================

def prepare_df(
    age,
    income,
    loan_amount,
    loan_tenure_months,
    credit_utilization_ratio,
    delinquent_ratio,
    avg_dpd_per_delinquency,
    num_open_accounts,
    residence_type,
    loan_purpose,
    loan_type,
):
    if income <= 0:
        raise ValueError("income must be greater than 0")

    input_data = {
        "age": age,
        "loan_tenure_months": loan_tenure_months,
        "number_of_open_accounts": num_open_accounts,
        "credit_utilization_ratio": credit_utilization_ratio,
        "loan_to_income": loan_amount / income,
        "delinquent_ratio": delinquent_ratio,
        "avg_dpd_per_delinquency": avg_dpd_per_delinquency,
        # One-hot encoded categoricals (dropped baseline = all 0s)
        "residence_type_Owned": 1 if residence_type == "Owned" else 0,
        "residence_type_Rented": 1 if residence_type == "Rented" else 0,
        "loan_purpose_Education": 1 if loan_purpose == "Education" else 0,
        "loan_purpose_Home": 1 if loan_purpose == "Home" else 0,
        "loan_purpose_Personal": 1 if loan_purpose == "Personal" else 0,
        "loan_type_Unsecured": 1 if loan_type == "Unsecured" else 0,
        # Placeholder columns required if present in cols_to_scale.
        # Verify none of these appear in model_data["features"].
        "number_of_dependants": 0,
        "years_at_current_address": 5,
        "zipcode": 12345,
        "sanction_amount": loan_amount,
        "processing_fee": 0,
        "gst": 0,
        "net_disbursement": loan_amount,
        "principal_outstanding": loan_amount,
        "bank_balance_at_application": 100000,
        "number_of_closed_accounts": 0,
        "enquiry_count": 0,
    }

    df = pd.DataFrame([input_data])
    df[cols_to_scale] = scaler.transform(df[cols_to_scale])
    df = df[features]
    return df


# ==========================================
# 3. CALCULATE CREDIT SCORE
# ==========================================

def calculate_credit_score(input_df, base_score=300, scale_length=600):
    default_probability = float(model.predict_proba(input_df)[:, 1][0])

    if not np.isfinite(default_probability):
        raise ValueError("Model returned a non-finite default probability")

    prob_clipped = np.clip(default_probability, 1e-10, 1 - 1e-10)
    logit = np.log(prob_clipped / (1 - prob_clipped))
    logit_clipped = np.clip(logit, LOGIT_MIN, LOGIT_MAX)

    # Higher default risk (higher logit) -> lower score
    normalized = (LOGIT_MAX - logit_clipped) / (LOGIT_MAX - LOGIT_MIN)

    # Round to int BEFORE rating so score and rating always match at boundaries
    credit_score = int(round(base_score + normalized * scale_length))
    rating = _get_rating(credit_score)

    return default_probability, credit_score, rating


# ==========================================
# 4. ASSIGN CREDIT RATING
# ==========================================

def _get_rating(score):
    if score > 750:
        return "Excellent"
    elif score > 650:
        return "Good"
    elif score > 500:
        return "Average"
    elif score >= 300:
        return "Poor"
    return "Undefined"


# ==========================================
# 5. PREDICT CREDIT RISK
# ==========================================

def predict(
    age,
    income,
    loan_amount,
    loan_tenure_months,
    credit_utilization_ratio,
    delinquent_ratio,
    avg_dpd_per_delinquency,
    num_open_accounts,
    residence_type,
    loan_purpose,
    loan_type,
):
    df = prepare_df(
        age,
        income,
        loan_amount,
        loan_tenure_months,
        credit_utilization_ratio,
        delinquent_ratio,
        avg_dpd_per_delinquency,
        num_open_accounts,
        residence_type,
        loan_purpose,
        loan_type,
    )
    return calculate_credit_score(df)


# ==========================================
# 6. CHECK MODEL STATUS
# ==========================================

def model_status():
    return {"model": "credit_risk", "status": "loaded"}