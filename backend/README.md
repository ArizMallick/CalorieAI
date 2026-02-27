# Backend Setup

## 1) Create/activate virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

## 2) Install dependencies

```bash
pip install -r requirements.txt
```

## 3) Configure environment variables

Copy `.env.example` values into your shell or `.env` file:

```bash
export MONGODB_URL="mongodb://127.0.0.1:27017"
export MONGODB_DB_NAME="calorie_tracker"
export SECRET_KEY="replace-with-a-long-random-secret"
export CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173"
```

## 4) Run API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 7200
```

## Notes

- Database hardening (indexes + validators) runs automatically at startup.
- DB health check endpoint: `GET /health/db`
- Authenticated profile endpoint: `GET /me`
- Security headers are applied for all responses.

## Training Scaffold

### 1) Arrange raw images

Place images in:

```text
backend/data/raw/images/<food_class_name>/*.jpg
```

### 2) Prepare split manifests/folders

```bash
python -m training.prepare_dataset \
  --images-root data/raw/images \
  --output-dir data/processed \
  --write-split-folders
```

### 3) Train classifier and export artifacts

```bash
python -m training.train_classifier \
  --data-dir data/processed/splits \
  --output-dir models \
  --epochs 5
```

This generates:
- `backend/models/classifier.pt`
- `backend/models/label_map.json`
- `backend/models/nutrition_map.json`

The API auto-loads these artifacts on startup via `app/ai_model.py`.

### 4) Evaluate classifier (confusion matrix + per-class metrics)

```bash
python -m training.evaluate \
  --data-dir data/processed/splits \
  --split test \
  --model-path models/classifier.pt \
  --output-dir models
```

This generates:
- `backend/models/eval_metrics_test.json`
- `backend/models/confusion_matrix_test.csv`

### 5) Render confusion matrix heatmap PNG

```bash
python -m training.render_confusion_heatmap \
  --input-csv models/confusion_matrix_test.csv \
  --output-png models/confusion_matrix_test.png \
  --title "Confusion Matrix (Test)"
```

This generates:
- `backend/models/confusion_matrix_test.png`
