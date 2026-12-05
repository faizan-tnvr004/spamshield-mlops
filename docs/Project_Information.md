# SpamShield technical information

## Update · 5 December 2026

The Phase 2 source, redesigned Streamlit UI, Compose stack, monitoring and drift checks are on main. The [CI build](https://github.com/faizan-tnvr004/spamshield-mlops/actions/runs/47527153478) published the runtime image, and the [manual retraining run](https://github.com/faizan-tnvr004/spamshield-mlops/actions/runs/47527308882) produced a candidate and evaluation artifact. See the [four-page report](SpamShield_Phase2.pdf) and [architecture diagram](Architecture.svg).

The [public Render API](https://spamshield-mlops-api.onrender.com/docs) passed a health check and returned a spam prediction. The [live response screenshot](evidence/render-prediction.png) is included in the updated four-page report. The separate Streamlit interface was verified locally.

## Historical snapshot · 4 December 2026

This reference describes the project as of 4 December 2026. The Phase 2 implementation was verified in the local checkout and is pending publication to GitHub.

| Area | Information |
| --- | --- |
| Dataset | [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) |
| Training pipeline | DVC stages for ingestion, validation, preprocessing, and training. Run `dvc repro` to reproduce the pipeline. |
| Model | TF-IDF and scikit-learn Multinomial Naive Bayes. Phase 1 recorded 99.03% accuracy and 0.9609 F1 on the stratified test split. |
| Registry | The Phase 1 report records `spamshield-classifier` version 1 in MLflow with the `staging` alias. |
| Model artifact | `models/model.joblib`, restored through DVC. The inference service applies the training text cleaner before prediction. |
| Serving | FastAPI exposes `POST /predict`, `GET /health`, and `GET /metrics`. Streamlit calls the API. |
| Monitoring | Request counts by HTTP status, latency, prediction counts by label, and structured prediction logs. |
| Deployment | Docker and Compose for the services. The intended cloud path uses GitHub Actions, AWS ECR, and EC2, with S3 planned for DVC storage. The existing DVC remote is DagsHub. |

`POST /predict` accepts a JSON object such as `{"text":"Are we still meeting tonight?"}`. The response contains `label` and `confidence`. Confidence is the model probability assigned to the returned class.

[GitHub repository](https://github.com/faizan-tnvr004/spamshield-mlops) · [DagsHub project](https://dagshub.com/faizan-tnvr004/spamshield-mlops) · [MLflow tracking server](https://dagshub.com/faizan-tnvr004/spamshield-mlops.mlflow) · [Phase 1 evidence](SpamShield_Milestone1.pdf)
