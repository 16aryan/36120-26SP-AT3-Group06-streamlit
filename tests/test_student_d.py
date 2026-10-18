"""Student D frontend must use HTTP for forecasts, never a local model."""

import importlib

from students import student_d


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
