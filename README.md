# API Testing & QA Automation Framework
An e-commerce REST API with a complete quality toolkit around it.

## Problem statement
APIs break quietly: bad input gets accepted, permissions leak, performance slips. Manual checking cannot catch this repeatably.

## Objectives and features
- FastAPI app with JWT login, roles, users, products, orders and stock control
- 63 Pytest cases (positive, negative, boundary) with HTML and coverage reports
- Postman collection, Locust load test, Bash log analysis, QA documents

## Stack
Python 3.12, FastAPI, Pydantic, SQLite, SQLAlchemy, Pytest, Requests, Postman, Locust, Bash, Black, Flake8

## Architecture
```mermaid
flowchart LR
  P[Pytest] & M[Postman] & L[Locust] --> A[FastAPI] --> D[(SQLite)]
  A --> G[application.log] --> B[Bash scripts]
```

## Structure
    app/          API      tests/        Pytest suite     utils/    client, helpers
    postman/      JSON     performance/  Locust           scripts/  log tools
    docs/         QA docs  logs/ reports/  generated output

## Install
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    python -c "import secrets; print(secrets.token_hex(32))"

Put that value in `SECRET_KEY`, and set `ADMIN_EMAIL` and `ADMIN_PASSWORD` (8+ characters).

## Start the backend
    uvicorn app.main:app --reload
Swagger: http://127.0.0.1:8000/docs

## Automated tests
    pytest
    black --check app tests utils performance
    flake8 app tests utils performance
Reports: `reports/test_report.html`, `reports/coverage/index.html`. Tests start their own server and database.

## Postman
Import `postman/api_collection.json` and `postman/environment.json`, select **Local**, fill `admin_email`, `admin_password` and `user_password` (8+), then run the whole collection in order with the backend running.

## Load tests (backend running)
Web UI at http://localhost:8089 (set users, spawn rate, duration, host):

    locust -f performance/locustfile.py

Command line:

    locust -f performance/locustfile.py --headless -u 10 -r 2 -t 30s --host http://127.0.0.1:8000 --html reports/locust_report.html

This creates test data, so use a disposable database.

## Log scripts (Linux, or Git Bash/WSL on Windows)
    bash scripts/find_errors.sh
    bash scripts/count_errors.sh
    bash scripts/find_warnings.sh
    bash scripts/generate_log_report.sh
    bash scripts/latest_logs.sh

## Sample reports
See [the execution report](docs/TEST_EXECUTION_REPORT.md) and `docs/samples/`.

## Screenshots
Capture these from your own run into `docs/screenshots/`: Swagger UI, Pytest HTML report, Postman runner, Locust charts.

## Future enhancements
GitHub Actions CI, login rate limiting, PostgreSQL, Docker, concurrency tests, Jira API integration.

## Publish to GitHub
    git init && git add . && git commit -m "API testing framework"
    git branch -M main && git remote add origin <your-repo-url> && git push -u origin main
