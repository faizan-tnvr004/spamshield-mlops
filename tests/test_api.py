"""Exercise the API with the same artifact used in production."""
import re

import pytest
from fastapi.testclient import TestClient

from src.api import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as session:
        yield session


def test_homepage_serves_checker(client):
    page = client.get("/")
    assert page.status_code == 200
    assert page.headers["content-type"].startswith("text/html")
    assert "Check an SMS" in page.text


def test_predict_and_monitor(client):
    assert client.get("/health").json() == {"status": "ok"}
    response = client.post("/predict", json={"text": "Congratulations! Claim your free prize now."})
    assert response.status_code == 200
    result = response.json()
    assert result["label"] == "spam"
    assert 0.5 <= result["confidence"] <= 1
    legitimate = client.post("/predict", json={"text": "Are we still meeting at your place for dinner tonight?"})
    assert legitimate.status_code == 200
    assert legitimate.json()["label"] == "not spam"
    assert client.post("/predict", json={"text": "!!!"}).status_code == 422

    scrape = client.get("/metrics").text
    assert re.search(r'spamshield_requests_total\{status="200"\} [1-9]', scrape)
    assert re.search(r'spamshield_requests_total\{status="422"\} [1-9]', scrape)
    assert "spamshield_request_duration_seconds_count" in scrape
    assert 'spamshield_predictions_total{label="spam"}' in scrape
    assert 'spamshield_predictions_total{label="not spam"}' in scrape
