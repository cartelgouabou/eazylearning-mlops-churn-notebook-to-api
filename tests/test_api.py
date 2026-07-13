"""Tests de contrat API FastAPI."""
import json
from pathlib import Path

from fastapi.testclient import TestClient

from src.api import app
from src.schemas import HealthOutput, PredictionOutput

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_CLIENT = json.loads((ROOT / "data" / "sample_client.json").read_text())

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    HealthOutput.model_validate(resp.json())


def test_predict_raw_client():
    resp = client.post("/predict", json=SAMPLE_CLIENT)
    assert resp.status_code == 200
    out = PredictionOutput.model_validate(resp.json())
    assert out.churn in ("yes", "no")
    assert 0 <= out.proba <= 1


def test_predict_invalid_enum():
    bad = {**SAMPLE_CLIENT, "gender": "Unknown"}
    resp = client.post("/predict", json=bad)
    assert resp.status_code == 422
