# Pediatric EHR

![CI/CD](https://github.com/shokhjakhon0606/pediatric-ehr-/actions/workflows/ci-cd.yml/badge.svg)

A web-based Electronic Health Record (EHR) system for pediatric practices. Doctors can register, manage
their child patients (demographics, allergies, medical history, photo) and schedule appointments.
Each doctor only sees their own patients.

**Stack:** Python 3.12 · Flask · Flask-SQLAlchemy · Flask-Login · MySQL (local) / PostgreSQL (staging) ·
Gunicorn · Docker · GitHub Actions · Render

## CI/CD pipeline

```mermaid
flowchart LR
    A[git push / PR] --> B[Lint & security<br/>flake8 · Bandit · pip-audit]
    B --> C[Tests<br/>pytest · SQLite + MySQL<br/>coverage ≥ 60%]
    C --> D[Docker build<br/>+ /health smoke test]
    D -->|main only| E[Push image<br/>to GHCR]
    E --> F[Auto-deploy<br/>to staging · Render]
    F --> G{Manual<br/>approval}
    G --> H[Production]
    B -. failure .-> X[Run fails · PR blocked<br/>email + summary]
    C -. failure .-> X
    D -. failure .-> X
```

| Stage | When | Tools |
|---|---|---|
| Lint & security scan | every push and PR | flake8, Bandit, pip-audit |
| Tests | every push and PR | pytest, pytest-cov; matrix Python 3.11/3.12 + MySQL 8 service |
| Build & smoke test | every push and PR | Docker, curl → `/health` |
| Push image | push to `main` | GitHub Container Registry |
| Deploy staging | push to `main` (automatic) | Render deploy hook + health check |
| Deploy production | after staging, **manual approval** | GitHub Environments |

The workflow is in [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml).

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env          # then edit values
python run.py                 # http://127.0.0.1:5000
```

With Docker:

```bash
docker build -t pediatric-ehr .
docker run -p 8000:8000 -e SECRET_KEY=dev -e DATABASE_URL=sqlite:////tmp/ehr.db pediatric-ehr
```

## Tests and checks

```bash
pytest --cov=app        # unit/integration tests (in-memory SQLite)
flake8 .                # lint
bandit -r app -ll       # security
pip-audit -r requirements.txt
```

## Configuration

All configuration comes from environment variables (see `.env.example`): `SECRET_KEY`, `DATABASE_URL`,
`FLASK_DEBUG`, `ADMIN_EMAIL`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`. No secrets are stored in the repository,
and uploaded patient photos are excluded from git.
