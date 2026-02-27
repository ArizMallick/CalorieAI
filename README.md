# Calorie Estimation Final

## Local run

### Backend

```bash
cd backend
source venv/bin/activate
venv/bin/python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 7200
```

### Frontend

```bash
cd frontend
npm run dev
```

## Docker deployment

```bash
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:7500`
- In Docker mode, frontend calls backend via internal proxy path `/api` (same-origin through nginx).

## Security hardening included

- Restricted CORS via `CORS_ORIGINS` env var.
- API security headers (frame/content/referrer/permissions policies).
- DB hardening startup (validators + indexes + duplicate email race-safe handling).

## CI pipeline

GitHub Actions workflow at `.github/workflows/ci.yml` runs:
- Backend tests: `pytest -q`
- Frontend tests: `npm run test`
- Frontend build: `npm run build`
