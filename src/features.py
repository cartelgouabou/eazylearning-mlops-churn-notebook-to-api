"""Feature engineering inference — miroir du notebook train_churn_model.ipynb.

Transforme les colonnes brutes Telco (format CSV) en features attendues
par le modèle (metadata['features']).
"""
from __future__ import annotations

SERVICE_COLS = [
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]

CATEGORICAL_FEATURES = [
    "gender",
    "Partner",
    "Dependents",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod",
]

RAW_INPUT_FEATURES = [
    "tenure",
    "MonthlyCharges",
    "TotalCharges",
    "SeniorCitizen",
    *CATEGORICAL_FEATURES,
]


def clean_raw_client(raw: dict) -> dict:
    """Nettoyage identique à l'EDA / section 4 du notebook."""
    data = raw.copy()
    data["TotalCharges"] = float(data["TotalCharges"])
    data["MonthlyCharges"] = float(data["MonthlyCharges"])
    data["tenure"] = int(data["tenure"])
    data["SeniorCitizen"] = int(data["SeniorCitizen"])

    # tenure=0 → pas encore de cumul, proxy = MonthlyCharges (EDA)
    if data["tenure"] == 0 and data["TotalCharges"] == 0:
        data["TotalCharges"] = data["MonthlyCharges"]

    return data


def engineer_features(raw: dict) -> dict:
    """Raw CSV-like → features attendues par le modèle."""
    data = clean_raw_client(raw)

    avg_monthly_total = data["TotalCharges"] / max(data["tenure"], 1)
    optional_services_count = sum(1 for col in SERVICE_COLS if data[col] == "Yes")
    charge_drift = data["MonthlyCharges"] - avg_monthly_total

    engineered = {
        "tenure": data["tenure"],
        "MonthlyCharges": data["MonthlyCharges"],
        "SeniorCitizen": data["SeniorCitizen"],
        "OptionalServicesCount": optional_services_count,
        "ChargeDrift": charge_drift,
    }
    for col in CATEGORICAL_FEATURES:
        engineered[col] = data[col]

    return engineered
