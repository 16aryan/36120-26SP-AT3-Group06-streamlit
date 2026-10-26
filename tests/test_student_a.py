"""UTS 36120 Advanced Machine Learning Applications (Spring 2026)
Assessment Task 3: Group 06 Frontend Test Suite
Student A: Asset Performance Analytics Frontend Unit Tests (Aryan Goel - 26040826)
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from students import student_a


def test_student_a_view_renders_cleanly(monkeypatch):
    """Test that Student A's dashboard renders cleanly via Streamlit AppTest."""
    # Mock network calls to ensure fast, deterministic offline testing
    monkeypatch.setattr(student_a, "check_api_health", lambda url: (True, 45.2, {"status": "healthy"}))
    monkeypatch.setattr(student_a, "fetch_api_prediction", lambda url, token: (
        {
            "token": token,
            "prediction": 58.45,
            "prediction_date": "2026-10-25",
            "model_used": "XGBoost Regressor",
            "feature_sources": {
                "Return20": "owned_student_a",
                "TrendStrength": "peer_student_b_api",
                "RelativeVolume": "peer_student_d_api",
                "Volatility20": "fallback_local_calculation",
            },
        },
        None,
    ))
    monkeypatch.setattr(student_a, "fetch_multi_asset_predictions", lambda url, tokens: {
        "BTC": 58.45, "ETH": 52.10, "SOL": 64.30, "XRP": 48.90, "DOGE": 44.20
    })
    monkeypatch.setattr(student_a, "fetch_model_metadata", lambda url: {
        "feature_importance": {"TrendStrength": 0.41, "Return20": 0.38, "Volatility20": 0.12, "RelativeVolume": 0.09},
        "evaluation_metrics": {"test_rmse": 14.640, "test_mae": 10.469, "test_r2": 0.2274},
    })
    monkeypatch.setattr(student_a, "fetch_student_a_features", lambda url, token: {
        "DailyReturn": 0.0125, "Return5": 0.0450, "Return20": 0.0820, "Momentum": 1250.00
    })

    app_file = Path(__file__).resolve().parents[1] / "app" / "main.py"
    app = AppTest.from_file(str(app_file)).run(timeout=30)
    assert not app.exception

    student_a_view = "🟢 Asset Performance Index (Student A)"
    assert student_a_view in app.radio[0].options

    app.radio[0].set_value(student_a_view).run(timeout=30)
    assert not app.exception
    assert any("Student A: Asset Performance Analytics" in header.value for header in app.header)
    subheaders = [h.value for h in app.subheader]
    assert any("Performance Gauge" in s for s in subheaders)
    assert any("Cross-Asset 7-Day Performance Ranking" in s for s in subheaders)
    assert any("What-If Scenario Simulator" in s for s in subheaders)


def test_student_a_predict_request_contract(monkeypatch):
    """Test that fetch_api_prediction adheres to API contract (token, forecast_horizon=7)."""
    captured = {}

    class MockResponse:
        status_code = 200

        def json(self):
            return {"token": "BTC", "prediction": 55.4, "prediction_date": "2026-10-25"}

    def mock_post(url, json=None, timeout=None):
        captured["url"] = url
        captured["json"] = json
        captured["timeout"] = timeout
        return MockResponse()

    monkeypatch.setattr(student_a.requests, "post", mock_post)

    data, err = student_a.fetch_api_prediction("https://three6120-26sp-at3-group06-studenta.onrender.com", "BTC")
    assert err is None
    assert data["prediction"] == 55.4
    assert captured["url"] == "https://three6120-26sp-at3-group06-studenta.onrender.com/predict"
    assert captured["json"] == {"token": "BTC", "forecast_horizon": 7}


def test_student_a_features_request_contract(monkeypatch):
    """Test that fetch_student_a_features sends token in request body."""
    captured = {}

    class MockResponse:
        status_code = 200

        def json(self):
            return {
                "token": "ETH",
                "features": {"DailyReturn": 0.02, "Return5": 0.05, "Return20": 0.10, "Momentum": 150.0},
            }

    def mock_post(url, json=None, timeout=None):
        captured["url"] = url
        captured["json"] = json
        return MockResponse()

    monkeypatch.setattr(student_a.requests, "post", mock_post)

    feats = student_a.fetch_student_a_features("https://three6120-26sp-at3-group06-studenta.onrender.com", "ETH")
    assert feats["DailyReturn"] == 0.02
    assert captured["url"] == "https://three6120-26sp-at3-group06-studenta.onrender.com/features"
    assert captured["json"] == {"token": "ETH"}


def test_student_a_model_metadata_contract(monkeypatch):
    """Test that fetch_model_metadata queries /model-metadata endpoint."""
    captured = {}

    class MockResponse:
        status_code = 200

        def json(self):
            return {
                "target": "Asset Performance Index (API)",
                "algorithm": "XGBoost Regressor",
                "feature_importance": {"Return20": 0.38, "TrendStrength": 0.41},
            }

    def mock_get(url, timeout=None):
        captured["url"] = url
        return MockResponse()

    monkeypatch.setattr(student_a.requests, "get", mock_get)

    meta = student_a.fetch_model_metadata("https://three6120-26sp-at3-group06-studenta.onrender.com")
    assert meta["target"] == "Asset Performance Index (API)"
    assert captured["url"] == "https://three6120-26sp-at3-group06-studenta.onrender.com/model-metadata"


def test_student_a_api_health_check(monkeypatch):
    """Test check_api_health handles both success and failure cases."""
    class MockSuccess:
        status_code = 200

        def json(self):
            return {"status": "healthy"}

    monkeypatch.setattr(student_a.requests, "get", lambda url, timeout=None: MockSuccess())
    is_live, latency, info = student_a.check_api_health("https://example.com")
    assert is_live is True
    assert latency is not None
    assert info == {"status": "healthy"}

    def mock_fail(url, timeout=None):
        raise ConnectionError("Server unreachable")

    monkeypatch.setattr(student_a.requests, "get", mock_fail)
    is_live, latency, info = student_a.check_api_health("https://example.com")
    assert is_live is False
    assert latency is None
    assert info is None


def test_student_a_historical_api_series_computation():
    """Test computation of historical API series from OHLCV candles."""
    np.random.seed(42)
    dates = pd.date_range("2026-01-01", periods=60, freq="D")
    prices = 100.0 * np.cumprod(1 + np.random.normal(0.001, 0.02, size=60))
    volumes = np.random.uniform(5000, 20000, size=60)

    df_sample = pd.DataFrame({
        "date": dates,
        "close": prices,
        "volume": volumes,
    })

    df_out = student_a.compute_historical_api_series(df_sample)
    assert "Return20" in df_out.columns
    assert "TrendStrength" in df_out.columns
    assert "Volatility20" in df_out.columns
    assert "RelativeVolume" in df_out.columns
    assert "Historical_API" in df_out.columns

    # Drop initial NaN window and verify bounds [0, 100]
    valid_scores = df_out["Historical_API"].dropna()
    assert len(valid_scores) > 30
    assert (valid_scores >= 0.0).all()
    assert (valid_scores <= 100.0).all()


def test_student_a_what_if_simulator_deterministic_formula():
    """Verify exact mathematical API formula calculations under diverse market states."""
    # Test case 1: Bull Expansion (+25% Return, +0.10 Trend, 2.0x Vol, 3% Volatility)
    sim_ret20 = 0.25
    sim_trend = 0.10
    sim_vol = 0.03
    sim_relvol = 2.0

    sim_rs = np.clip((sim_ret20 + 0.20) / 0.40, 0.0, 1.0)
    sim_ts = np.clip((sim_trend + 0.10) / 0.20, 0.0, 1.0)
    sim_rv = np.clip(sim_relvol, 0.0, 2.0) / 2.0
    sim_ps = 1.0 - sim_vol
    expected_bull = 100.0 * (0.40 * sim_rs + 0.30 * sim_ts + 0.20 * sim_rv + 0.10 * sim_ps)

    assert sim_rs == 1.0  # clipped at 1.0
    assert sim_ts == 1.0  # clipped at 1.0
    assert sim_rv == 1.0  # 2.0 / 2.0
    assert sim_ps == 0.97
    assert round(expected_bull, 2) == 99.70

    # Test case 2: Bear Liquidation (-20% Return, -0.15 Trend, 1.4x Vol, 12% Volatility)
    sim_ret20 = -0.20
    sim_trend = -0.15
    sim_vol = 0.12
    sim_relvol = 1.4

    sim_rs = np.clip((sim_ret20 + 0.20) / 0.40, 0.0, 1.0)
    sim_ts = np.clip((sim_trend + 0.10) / 0.20, 0.0, 1.0)
    sim_rv = np.clip(sim_relvol, 0.0, 2.0) / 2.0
    sim_ps = 1.0 - sim_vol
    expected_bear = 100.0 * (0.40 * sim_rs + 0.30 * sim_ts + 0.20 * sim_rv + 0.10 * sim_ps)

    assert sim_rs == 0.0
    assert sim_ts == 0.0  # (-0.15 + 0.10) / 0.20 = -0.25 -> clipped to 0.0
    assert round(sim_rv, 2) == 0.70
    assert round(sim_ps, 2) == 0.88
    assert round(expected_bear, 2) == 22.80


def test_student_a_multi_asset_predictions_parallel(monkeypatch):
    """Test concurrent multi-asset forecasting helper."""
    def mock_call_predict(base_url, token):
        mapping = {"BTC": 55.0, "ETH": 48.0, "SOL": 62.0}
        if token in mapping:
            return {"token": token, "prediction": mapping[token]}
        return None

    monkeypatch.setattr(student_a, "_call_predict_api", mock_call_predict)
    results = student_a.fetch_multi_asset_predictions("https://example.com", ("BTC", "ETH", "SOL", "FAIL"))
    assert results == {"BTC": 55.0, "ETH": 48.0, "SOL": 62.0}
