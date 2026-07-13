"""Cœur métier : charger les artefacts et prédire le churn d'un client.
"""
import json

import joblib
import pandas as pd

from src.features import engineer_features
from src.schemas import PredictionOutput
from src.settings import MODEL_DIR, ROOT

_model = None
_preprocessor = None
_metadata = None


def load_artifacts():
    """Charge (une seule fois) le modèle, le préprocesseur et les métadonnées."""
    global _model, _preprocessor, _metadata
    if _model is None:
        _model = joblib.load(MODEL_DIR / "churn_model.pkl")
        _preprocessor = joblib.load(MODEL_DIR / "preprocessor.pkl")
        _metadata = json.loads((MODEL_DIR / "metadata.json").read_text())
    return _model, _preprocessor, _metadata


def predict_one(raw_client: dict) -> PredictionOutput:
    """Prédit le churn pour un client (caractéristiques brutes CSV-like)."""
    # TODO BOOTCAMP :
    # 1. charger model, preprocessor, metadata via load_artifacts()
    model, preprocessor, metadata = load_artifacts()
    # 2. calculer les features avec engineer_features(raw_client)
    engineered = engineer_features(raw_client)
    # 3. réordonner les colonnes selon metadata["features"]
    features = metadata["features"]
    df = pd.DataFrame([engineered])[features]
    # 4. transformer avec le préprocesseur puis prédire la proba (classe positive)
    proba= float(model.predict_proba(preprocessor.transform(df))[:,1][0])
    threshold = metadata.get("threshold", 0.5)
    # 5. retourner PredictionOutput.from_proba(proba, metadata["threshold"])
    return PredictionOutput.from_proba(proba, threshold)


if __name__ == "__main__":
    sample = json.loads((ROOT / "data" / "sample_client.json").read_text())
    print("Client :", sample)
    result = predict_one(sample)
    print("Prédiction :", result.model_dump())
