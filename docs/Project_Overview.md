# SpamShield project overview

SpamShield classifies SMS messages as **spam** or **not spam** and shows the model's confidence for the returned label. The project demonstrates a reproducible ML workflow from data ingestion through training, serving, and monitoring.

## How it works

1. DVC runs ingestion, validation, preprocessing, and training against the UCI SMS Spam Collection.
2. The project compares Logistic Regression, Naive Bayes, and Random Forest using TF-IDF features. MLflow tracks experiments and registers the best model.
3. FastAPI loads the fitted model and serves predictions. A Streamlit form calls the API and displays the result.
4. Docker packages the service. The Phase 2 workflow defines automated tests, an image build, container smoke tests, and an AWS deployment path.

## Current status

Phase 1 delivered the training pipeline and a registered Naive Bayes model. The Phase 2 API, UI, and service metrics have been tested locally. The live cloud rollout and submission package are pending.

See the [milestone report](SpamShield_Milestone1.pdf), [technical information](Project_Information.md), [progress report](Project_Progress_Report.md), and [remaining work](Phase2_Remaining_Work.md).
