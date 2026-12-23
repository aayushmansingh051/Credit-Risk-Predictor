import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator

from prediction_helper import model_status, predict

logger = logging.getLogger(__name__)

app = FastAPI(title="Credit Risk Predictor API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        # Add your exact production Vercel URL here once deployed, e.g.:
        # "https://credit-risk-predictor.vercel.app",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",  # Restrict to your own app in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreditRiskInput(BaseModel):
    age: int = Field(ge=18, lt=100)
    income: float = Field(gt=0)
    loan_amount: float = Field(gt=0)
    loan_tenure_months: int = Field(gt=0)
    credit_utilization_ratio: float = Field(ge=0, le=100)
    total_loan_months: int = Field(gt=0)
    delinquent_months: int = Field(ge=0)
    total_dpd: int = Field(ge=0)
    num_open_accounts: int = Field(ge=0)
    residence_type: str
    loan_purpose: str
    loan_type: str

    @model_validator(mode="after")
    def check_delinquency_fields(self):
        if self.delinquent_months > self.total_loan_months:
            raise ValueError("delinquent_months cannot exceed total_loan_months")
        if self.delinquent_months == 0 and self.total_dpd > 0:
            raise ValueError("total_dpd cannot be greater than 0 when delinquent_months is 0")
        return self


class CreditRiskOutput(BaseModel):
    default_probability: float
    credit_score: int
    rating: str


@app.get("/")
def root():
    return {"status": "ok", "message": "Credit Risk Predictor API is running"}


@app.get("/model_status")
def get_model_status():
    return model_status()


@app.post("/predict_credit_risk", response_model=CreditRiskOutput)
def predict_credit_risk(payload: CreditRiskInput):
    try:
        delinquent_ratio = (payload.delinquent_months / payload.total_loan_months) * 100
        avg_dpd_per_delinquency = (
            payload.total_dpd / payload.delinquent_months
            if payload.delinquent_months > 0
            else 0.0
        )

        probability, credit_score, rating = predict(
            payload.age,
            payload.income,
            payload.loan_amount,
            payload.loan_tenure_months,
            payload.credit_utilization_ratio,
            delinquent_ratio,
            avg_dpd_per_delinquency,
            payload.num_open_accounts,
            payload.residence_type,
            payload.loan_purpose,
            payload.loan_type,
        )

        return CreditRiskOutput(
            default_probability=float(probability),
            credit_score=int(credit_score),
            rating=str(rating),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="Internal prediction error")