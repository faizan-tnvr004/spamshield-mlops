"""Serve the fitted SpamShield pipeline and expose service metrics."""
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter

import joblib
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

from src.drift import DriftMonitor
from src.model_store import restore
from src.preprocess import clean

logger = logging.getLogger("uvicorn.error")
registry = CollectorRegistry()
requests = Counter("spamshield_requests", "Prediction requests", ["status"], registry=registry)
latency = Histogram("spamshield_request_duration_seconds", "Prediction request latency", registry=registry)
predictions = Counter("spamshield_predictions", "Predictions by label", ["label"], registry=registry)


@asynccontextmanager
async def lifespan(app: FastAPI):
    model_path = Path(os.getenv("SPAMSHIELD_MODEL_PATH", "models/model.joblib"))
    restore(model_path)
    app.state.model = joblib.load(model_path)
    counts = app.state.model.named_steps['clf'].class_count_
    app.state.drift = DriftMonitor(float(counts[1] / counts.sum()))
    yield


app = FastAPI(title="SpamShield", lifespan=lifespan)


class PredictionInput(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


class Prediction(BaseModel):
    label: str
    confidence: float


@app.middleware("http")
async def measure_predictions(request, call_next):
    if request.url.path != "/predict":
        return await call_next(request)
    started = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        elapsed = perf_counter() - started
        requests.labels(status=str(status)).inc()
        latency.observe(elapsed)
        logger.info(
            "prediction status=%d duration_ms=%.2f label=%s",
            status,
            elapsed * 1000,
            getattr(request.state, "prediction_label", "-"),
        )


@app.get("/", include_in_schema=False)
def homepage():
    return FileResponse(Path(__file__).with_name("index.html"), media_type="text/html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=Prediction)
def predict(message: PredictionInput, request: Request):
    cleaned = clean(message.text)
    if not cleaned:
        raise HTTPException(status_code=422, detail="Enter an SMS with text or numbers.")
    model = app.state.model
    probabilities = model.predict_proba([cleaned])[0]
    selected = probabilities.argmax()
    label = "spam" if model.classes_[selected] == 1 else "not spam"
    request.state.prediction_label = label
    app.state.drift.observe(label == 'spam')
    predictions.labels(label=label).inc()
    return Prediction(label=label, confidence=float(probabilities[selected]))


@app.get("/metrics")
def metrics():
    return Response(generate_latest(registry), headers={"Content-Type": CONTENT_TYPE_LATEST})


@app.get("/drift")
def drift():
    return app.state.drift.snapshot()
