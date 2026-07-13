"""Tests du feature engineering inference."""
import json
from pathlib import Path

import pytest

from src.features import clean_raw_client, engineer_features

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_CLIENT = json.loads((ROOT / "data" / "sample_client.json").read_text())


def test_engineer_features_sample_client():
    out = engineer_features(SAMPLE_CLIENT)
    assert out["OptionalServicesCount"] == 4
    assert out["ChargeDrift"] == pytest.approx(103.2 - 7362.9 / 72)
    assert "TotalCharges" not in out
    assert "AvgMonthlyTotal" not in out


def test_tenure_zero_imputation():
    raw = {
        **SAMPLE_CLIENT,
        "tenure": 0,
        "TotalCharges": 0,
        "MonthlyCharges": 29.85,
    }
    cleaned = clean_raw_client(raw)
    assert cleaned["TotalCharges"] == 29.85

    out = engineer_features(raw)
    assert out["ChargeDrift"] == pytest.approx(0.0)
    assert out["OptionalServicesCount"] == 4
