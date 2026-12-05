# SpamShield Phase 2 — Remaining Work

## Update · 5 December 2026

The Phase 2 source, redesigned Streamlit UI, Compose stack, monitoring and drift checks are on main. The [CI build](https://github.com/faizan-tnvr004/spamshield-mlops/actions/runs/47527153478) published the runtime image, and the [manual retraining run](https://github.com/faizan-tnvr004/spamshield-mlops/actions/runs/47527308882) produced a candidate and evaluation artifact. See the [four-page report](SpamShield_Phase2.pdf) and [architecture diagram](Architecture.svg).

The [public Render API](https://spamshield-mlops-api.onrender.com/docs) passed a health check and returned a spam prediction. The [live response screenshot](evidence/render-prediction.png) is included in the updated four-page report. The separate Streamlit interface was verified locally.

## Historical snapshot · 4 December 2026

Status as of 4 December 2026. This is a progress report for the Phase 2 rubric.

## Completed locally

- Phase 1 provides a reproducible DVC pipeline, MLflow experiment tracking and model registration, and a fitted Naive Bayes classifier. The saved model serves predictions without retraining.
- FastAPI exposes `POST /predict`, `GET /health`, and `GET /metrics`. The Streamlit form was tested end to end, and the API pytest test passed.
- The Docker image built successfully. Compose defines health checks for both services. Prometheus metrics and structured logs cover latency, request counts by HTTP status, and predictions by label.
- The local GitHub Actions workflow defines pytest, image build, container smoke tests, and conditional ECR publishing and EC2 deployment. GitHub showed no workflow runs at the time of this check.

## Remaining deliverables

| Deliverable | Work remaining |
| --- | --- |
| Single-command container startup | Add a Compose build configuration so the API and UI can build and start together with `docker compose up --build`. Verify the command with the DVC-restored model. |
| CI/CD | Add a linting step. Commit and push the Phase 2 code, verify a passing GitHub Actions run, and capture it for the report. |
| Cloud deployment | Configure a cloud deployment and verify a live URL. The existing AWS workflow needs S3 for the DVC artifacts, an ECR repository, an EC2 target, and GitHub OIDC configuration. The rubric also accepts other cloud providers. |
| Drift and retraining | Compare recent predictions or input features to a reference baseline, report drift when thresholds are reached, and provide a documented trigger or hook for the existing `dvc repro` retraining pipeline. Immediate model retraining is unnecessary. |
| Architecture diagram | Show DVC storage, the training pipeline and MLflow registry, GitHub Actions, the deployed API and UI containers, and the monitoring and retraining flow. |
| Final PDF report | Write the 3–4 page report with the project summary, architecture diagram, GitHub and DagsHub/MLflow links, and live URL. Include screenshots of passing CI/CD, running containers, monitoring or logs, and live API or UI output. |
| Submission ZIP | Package the complete Phase 1 and Phase 2 project as `<GroupRollNumbers>_Phase2.zip`. Include source, tests, Docker and CI files, DVC configuration, dependencies, README, diagram, and report. Exclude raw datasets, large model weights, `.git/`, virtual environments, and `__pycache__/`. |

The Phase 2 implementation files were still local when this report was prepared. Capture the report screenshots after CI and the cloud deployment pass, then verify the ZIP contents before submission.
