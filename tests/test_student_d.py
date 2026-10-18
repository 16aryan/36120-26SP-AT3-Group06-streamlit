"""Student D frontend must use HTTP for forecasts, never a local model."""

from students import student_d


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
