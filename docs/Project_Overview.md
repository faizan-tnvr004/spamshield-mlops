# SpamShield project overview

## Update · 5 December 2026

The Phase 2 source, redesigned Streamlit UI, Compose stack, monitoring and drift checks are on main. The [CI build](https://github.com/faizan-tnvr004/spamshield-mlops/actions/runs/47527153478) published the runtime image, and the [manual retraining run](https://github.com/faizan-tnvr004/spamshield-mlops/actions/runs/47527308882) produced a candidate and evaluation artifact. See the [four-page report](SpamShield_Phase2.pdf) and [architecture diagram](Architecture.svg).

The [public Render API](https://spamshield-mlops-api.onrender.com/docs) passed a health check and returned a spam prediction. The [live response screenshot](evidence/render-prediction.png) is included in the updated four-page report. The separate Streamlit interface was verified locally.

## Historical snapshot · 4 December 2026

SpamShield classifies SMS messages as **spam** or **not spam** and shows the model's confidence for the returned label. The project demonstrates a reproducible ML workflow from data ingestion through training, serving, and monitoring.

## How it works

1. DVC runs ingestion, validation, preprocessing, and training against the UCI SMS Spam Collection.
2. The project compares Logistic Regression, Naive Bayes, and Random Forest using TF-IDF features. MLflow tracks experiments and registers the best model.
3. FastAPI loads the fitted model and serves predictions. A Streamlit form calls the API and displays the result.
4. Docker packages the service. The Phase 2 workflow defines automated tests, an image build, container smoke tests, and an AWS deployment path.

## Current status

Phase 1 delivered the training pipeline and a registered Naive Bayes model. The Phase 2 API, UI, and service metrics have been tested locally. The live cloud rollout and submission package are pending.

See the [milestone report](SpamShield_Milestone1.pdf), [technical information](Project_Information.md), [progress report](Project_Progress_Report.md), and [remaining work](Phase2_Remaining_Work.md).
