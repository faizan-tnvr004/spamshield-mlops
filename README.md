# SpamShield — SMS spam detection and MLOps

[Open the SMS checker](https://spamshield-mlops-api.onrender.com/). Paste a message and select **Check message**. [Interactive API docs](https://spamshield-mlops-api.onrender.com/docs). [Service health](https://spamshield-mlops-api.onrender.com/health).

SMS spam detection pipeline: DVC-versioned data, validated, trained with a baseline (Logistic Regression) and
two further models (Naive Bayes, Random Forest), tracked in MLflow and registered in the Model Registry (Staging).

Dataset: [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) (5,574 messages).

## Setup
```bash
python -m venv .venv && source .venv/Scripts/activate   # Windows Git Bash; use .venv/bin/activate on Linux/macOS
pip install -r requirements.txt
```

### Remote configuration (DagsHub) — credentials stay out of git
```bash
# DVC remote
dvc remote add -d origin https://dagshub.com/<user>/<repo>.dvc
dvc remote modify origin --local auth basic
dvc remote modify origin --local user <dagshub-user>
dvc remote modify origin --local password <dagshub-token>
# MLflow remote
export MLFLOW_TRACKING_URI=https://dagshub.com/<user>/<repo>.mlflow
export MLFLOW_TRACKING_USERNAME=<dagshub-user>
export MLFLOW_TRACKING_PASSWORD=<dagshub-token>
```
If `MLFLOW_TRACKING_URI` is unset, MLflow logs to local `./mlruns` (dev only).

## Run
```bash
dvc repro        # ingest -> validate -> preprocess -> train (all stages)
dvc push         # upload data/models to the DVC remote
dvc dag          # pipeline diagram
```
Everything is parameterised in `params.yaml`; changing a parameter re-runs only affected stages.

## Pipeline stages (`dvc.yaml`)
| Stage | Script | Output |
|---|---|---|
| ingest | `src/ingest.py` | `data/raw/sms.csv` (downloaded from UCI) |
| validate | `src/validate.py` | `reports/validation.json` (schema, nulls, label set, text length range, row count, spam ratio); fails the pipeline on error |
| preprocess | `src/preprocess.py` | `data/processed/{train,test}.csv` (clean, dedupe, stratified split) |
| train | `src/train.py` | `models/model.joblib`, `reports/metrics.json`; logs 3 MLflow runs, registers best-F1 model → Staging |

## Results (test set)
| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Logistic Regression (baseline) | 0.9845 | 0.9915 | 0.8855 | 0.9355 |
| Naive Bayes (main) | 0.9903 | 0.9840 | 0.9389 | 0.9609 |
| Random Forest | 0.9884 | 1.0000 | 0.9084 | 0.9520 |

## Structure
```
dvc.yaml / dvc.lock   pipeline definition and locked hashes
params.yaml           all hyperparameters and config
src/                  ingest, validate, preprocess, train
data/                 raw + processed data (DVC-tracked, not in git)
models/               model weights (DVC-tracked, not in git)
reports/              metrics and validation output
```
## Serving and deployment

The API loads the fitted DVC artifact at startup and applies the training text cleaner before making a prediction. Confidence is the probability the model assigns to the returned label.

Restore the model with `dvc pull models/model.joblib` if needed. Install the serving dependencies with `pip install -r requirements-serving.txt`. Run these commands in separate terminals from the repository root.

```bash
python -m uvicorn src.api:app --port 8000
python -m streamlit run src/ui.py
```

Open http://localhost:8501 for the UI or http://localhost:8000/docs for the API. The API exposes `POST /predict` (JSON body with a `text` field), `GET /health`, and Prometheus-formatted `GET /metrics`. Metrics include prediction request counts by HTTP status, request latency, and predictions by label. The API also writes status, elapsed time, and label to container logs without storing SMS text. Metrics reset when the API restarts.

### Start the full stack

Run `docker compose up --build -d --wait` from the repository root. Open http://localhost:8501 for the UI and http://localhost:8000/docs for the API. The API restores the existing DagsHub artifact on first startup and verifies the release checksum. Stop with `docker compose down`. Use API_PORT and UI_PORT to override host ports.

### Monitoring and retraining

GET /drift compares spam prevalence in the last 100 predictions with the fitted model's training label prevalence. After 50 observations, an absolute shift of at least 15 percentage points flags drift. Each API process owns a window that resets on restart. Review representative labeled messages to assess whether accuracy has changed. GET /metrics exports request counts by status, latency and prediction totals. For the error rate, divide error responses by all responses over the same interval.

Select **Actions → Retrain candidate → Run workflow** after reviewing drift. DVC reproduces training and the workflow uploads candidate weights, metrics and the lockfile for review. Promotion is manual. Main-branch CI publishes the tested runtime to GHCR.

![SpamShield architecture](docs/Architecture.svg)

### AWS and GitHub Actions setup

1. Create an S3 bucket and prefix for DVC. From a checkout with the DVC objects available locally, install S3 support and upload them using AWS credentials scoped to the bucket. The DagsHub remote remains the local default.

   ```bash
   pip install 'dvc[s3]'
   dvc remote add --local s3 s3://YOUR_BUCKET/spamshield
   dvc push -r s3
   ```

2. Create a private ECR repository and an EC2 instance in the same AWS Region. Use an x86-64 Linux instance with Docker, Docker Compose v2, AWS CLI v2, and a running SSM Agent. The instance role needs Systems Manager managed-node access and ECR image-pull permissions. Allow UI access on port 8501 only from intended client addresses. The API and metrics bind to the EC2 loopback interface.
3. Configure a GitHub OIDC role restricted to this repository's `main` branch. Grant it read access to the DVC S3 prefix, ECR image push access, and permission to send `AWS-RunShellScript` to the intended instance and read command results. Set GitHub Actions repository variables `AWS_REGION`, `AWS_ROLE_ARN`, `DVC_S3_URL`, `ECR_REPOSITORY`, and `EC2_INSTANCE_ID`. For branches that pull from a private DagsHub remote, set `DAGSHUB_USER` and `DAGSHUB_TOKEN` as Actions secrets.
4. Push to `main` or run the workflow on `main` manually. The workflow tests and builds on pushes, and on configured main runs it pushes the image to ECR and deploys it by digest. Both containers must pass health checks. If a health check fails during an upgrade, deployment attempts to restore the previous release.

On EC2, view metrics with `curl http://127.0.0.1:8000/metrics` and prediction logs with `cd /opt/spamshield && sudo docker compose logs api`.
