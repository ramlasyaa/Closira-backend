# Closira Backend Pipeline 

Closira is a lightweight, AI-powered customer communication platform built for small and medium businesses (SMBs). This repository contains the core backend REST API that handles inbound customer enquiries, processes them asynchronously against business-defined SOPs, schedules follow-ups, and manages human escalations.

Built with **Python**, **FastAPI**, and **SQLite**, this backend demonstrates a clean, scalable architecture for automated customer service routing.

## Features
- **Async SOP Matching:** Leverages `FastAPI BackgroundTasks` for non-blocking, async evaluation of incoming messages using keyword-based logic.
- **RESTful Endpoints:** Complete API for enquiry creation, follow-ups, escalations, and history tracking.
- **Event-Driven History:** Comprehensive timeline tracking via the `HistoryEvent` model, capturing the lifecycle of every enquiry.
- **Structured Logging:** Configured with `python-json-logger` for robust, machine-readable JSON logging.
- **Interactive Documentation:** Auto-generated Swagger UI (`/docs`).

## Tech Stack
- **Framework:** FastAPI
- **Database:** SQLite (managed via SQLAlchemy ORM)
- **Validation:** Pydantic
- **Server:** Uvicorn

## Setup & Run Instructions

### Prerequisites
- Python 3.9+

### 1. Install Dependencies
It is recommended to use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the Application
Start the Uvicorn server locally:
```bash
uvicorn app.main:app --reload
```
The server will start on `http://127.0.0.1:8000`.

### 3. API Documentation & Testing
You can interact with the API directly via the Swagger UI:
- **Swagger Docs:** `http://127.0.0.1:8000/docs`

Additionally, a complete `.http` file is provided in `tests/test_api.http` with example payloads for all major endpoints.

## Architecture & Design Decisions

### Database Choice (SQLite vs PostgreSQL)
The application currently uses SQLite for maximum portability and zero-setup demonstration purposes. Because the application strictly uses the SQLAlchemy ORM, migrating to a production PostgreSQL database requires only a single-line configuration change to the `DATABASE_URL` in `database.py`.

### Async Processing
To ensure that inbound API requests aren't blocked by slow SOP matching or downstream AI processing, `FastAPI BackgroundTasks` are utilized to offload work to the event loop. While robust message brokers like Celery/Redis are standard for heavy distributed workloads, `BackgroundTasks` was chosen to keep this application lightweight, self-contained, and easy to deploy.
