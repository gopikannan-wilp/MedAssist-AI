# MediAssist AI

MediAssist AI is an API-driven healthcare AI application created for the
BITS Pilani API-driven Cloud Native Solutions Assignment II.

## Current Features

- FastAPI backend
- Swagger/OpenAPI documentation
- Health-check endpoint
- Environment-based configuration
- Automated tests
- Docker support
- Foundation folders for NLP, computer vision, fine-tuning, evaluation, and LLMOps

## Start Locally

```bash
source .venv/bin/activate
./run_api.sh
```

Open:

- Application: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/health

## Run Tests

```bash
./run_tests.sh
```

## Docker

```bash
docker compose up --build
```

## Security

Never commit `.env` or API keys to GitHub.
