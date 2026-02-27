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
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Notes

- Database hardening (indexes + validators) runs automatically at startup.
- DB health check endpoint: `GET /health/db`
- Authenticated profile endpoint: `GET /me`
- Security headers are applied for all responses.
