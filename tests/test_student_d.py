"""Student D frontend must use HTTP for forecasts, never a local model."""

import importlib
import urllib.request
from pathlib import Path

from streamlit.testing.v1 import AppTest

from students import student_d


def test_student_d_view_works_when_student_c_module_is_absent(monkeypatch):
    def offline_market(*args, **kwargs):
        raise OSError("offline test market")

    monkeypatch.setattr(urllib.request, "urlopen", offline_market)
    monkeypatch.setattr(student_d, "load_prediction", lambda token: {
        "prediction": "Hold", "confidence": 0.5,
        "prediction_date": "2026-10-17", "forecast_date": "2026-10-24",
        "features": {}, "feature_sources": {}, "class_probabilities": {},
        "degraded": False,
    })
    monkeypatch.setattr(student_d, "load_owned_features", lambda token: {
        "features": {"SMA20Volume": 100.0, "RelativeVolume": 1.2},
    })
    monkeypatch.setattr(student_d, "load_metadata", lambda: {
        "feature_importance_gain": {}, "test_metrics": {},
    })

    app_file = Path(__file__).resolve().parents[1] / "app" / "main.py"
    app = AppTest.from_file(str(app_file)).run(timeout=30)
    assert not app.exception
    student_d_view = "🟩 Trading Opportunity Rating (Student D)"
    assert student_d_view in app.radio[0].options

    app.radio[0].set_value(student_d_view).run(timeout=30)
    assert not app.exception
    assert any("Trading Opportunity Rating" in header.value for header in app.header)


def test_predict_uses_deployed_api_without_environment_override(monkeypatch):
    captured = {}
    original_api_url = student_d.API_URL

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"prediction": "Hold"}

    def post(url, json, timeout):
        captured["url"] = url
        return Response()

    try:
        monkeypatch.delenv("STUDENT_D_API_URL", raising=False)
        importlib.reload(student_d)
        monkeypatch.setattr(student_d.requests, "post", post)
        student_d._post("/predict", "BTC")
        assert captured["url"] == "https://three6120-26sp-at3-group06-studentd.onrender.com/predict"
    finally:
        monkeypatch.setattr(student_d, "API_URL", original_api_url)


def test_predict_request_contract(monkeypatch):
    captured = {}

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"prediction": "Hold", "confidence": 0.6}

    def post(url, json, timeout):
        captured.update(url=url, json=json, timeout=timeout)
        return Response()

    monkeypatch.setattr(student_d, "API_URL", "https://example.org")
    monkeypatch.setattr(student_d.requests, "post", post)
    assert student_d._post("/predict", "BTC")["prediction"] == "Hold"
    assert captured == {"url": "https://example.org/predict",
                        "json": {"token": "BTC", "forecast_horizon": 7}, "timeout": 60}


def test_owned_feature_request_has_no_horizon(monkeypatch):
    captured = {}

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"features": {"RelativeVolume": 1.2}}

    def post(url, json, timeout):
        captured.update(json)
        return Response()

    monkeypatch.setattr(student_d.requests, "post", post)
    student_d._post("/features", "ETH")
    assert captured == {"token": "ETH"}
