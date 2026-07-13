"""Contrats Pydantic entrée/sortie de l'API churn."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


class RawClientInput(BaseModel):
    """Contrat API = colonnes Telco brutes (sans customerID, sans Churn)."""

    tenure: int = Field(ge=0, le=72)
    MonthlyCharges: float = Field(ge=0)
    TotalCharges: float = Field(ge=0)
    SeniorCitizen: Literal[0, 1]
    gender: Literal["Female", "Male"]
    Partner: Literal["Yes", "No"]
    Dependents: Literal["Yes", "No"]
    PhoneService: Literal["Yes", "No"]
    MultipleLines: Literal["Yes", "No", "No phone service"]
    InternetService: Literal["DSL", "Fiber optic", "No"]
    OnlineSecurity: Literal["Yes", "No", "No internet service"]
    OnlineBackup: Literal["Yes", "No", "No internet service"]
    DeviceProtection: Literal["Yes", "No", "No internet service"]
    TechSupport: Literal["Yes", "No", "No internet service"]
    StreamingTV: Literal["Yes", "No", "No internet service"]
    StreamingMovies: Literal["Yes", "No", "No internet service"]
    Contract: Literal["Month-to-month", "One year", "Two year"]
    PaperlessBilling: Literal["Yes", "No"]
    PaymentMethod: Literal[
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    ]

    @model_validator(mode="after")
    def impute_new_client_charges(self) -> "RawClientInput":
        # TODO BOOTCAMP : si tenure == 0 et TotalCharges == 0,
        # imputer TotalCharges avec MonthlyCharges (règle métier vue dans l'EDA)
        if self.tenure ==0 and self.TotalCharges ==0:
            self.TotalCharges = self.MonthlyCharges
        return self

    model_config = {
        "json_schema_extra": {
            "example": {
                "tenure": 72,
                "MonthlyCharges": 103.2,
                "TotalCharges": 7362.9,
                "SeniorCitizen": 0,
                "gender": "Female",
                "Partner": "Yes",
                "Dependents": "Yes",
                "PhoneService": "Yes",
                "MultipleLines": "Yes",
                "InternetService": "Fiber optic",
                "OnlineSecurity": "No",
                "OnlineBackup": "Yes",
                "DeviceProtection": "Yes",
                "TechSupport": "No",
                "StreamingTV": "Yes",
                "StreamingMovies": "Yes",
                "Contract": "One year",
                "PaperlessBilling": "Yes",
                "PaymentMethod": "Credit card (automatic)",
            }
        }
    }


class PredictionOutput(BaseModel):
    churn: Literal["yes", "no"]
    proba: float = Field(ge=0.0, le=1.0)

    @classmethod
    def from_proba(cls, proba: float, threshold: float) -> PredictionOutput:
        proba = round(float(proba), 4)
        churn = "yes" if proba >= threshold else "no"
        return cls(churn=churn, proba=proba)


class HealthOutput(BaseModel):
    status: Literal["ok"]
