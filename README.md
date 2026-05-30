# Closira Enquiry Pipeline (Breakout Backend Assignment)

This repository contains the backend implementation for the Closira customer enquiry pipeline, built with Python, FastAPI, and SQLite.

## Features
- Complete REST API adhering to assignment specs.
- Asynchronous SOP matching utilizing keyword logic.
- Automated escalation triggers for unrecognized enquiries.
- Comprehensive database models for Enquiry and History Events.
- Structured JSON logging.
- Auto-generated interactive Swagger API documentation.

## Architecture & Decisions

### 1. Database (SQLite over PostgreSQL)
For an assignment evaluating logic and backend structure, **SQLite** was chosen to completely eliminate Docker/PostgreSQL dependency overhead for the reviewer. The application uses SQLAlchemy ORM, meaning migrating this exact code to PostgreSQL in production requires only a single line change in `database.py` (updating `DATABASE_URL`).

### 2. Async Processing: FastAPI BackgroundTasks vs Celery
**FastAPI BackgroundTasks** was intentionally selected over Celery for this specific prototype. 
- **Trade-offs**: Celery requires setting up a message broker (like Redis or RabbitMQ) and running a separate worker process. For a lightweight, local demonstration of async concepts, `BackgroundTasks` executes in the same process loop, massively simplifying the setup for reviewers while still proving a solid understanding of non-blocking task offloading. 
- **Scalability Note**: In a true production environment where tasks might take several minutes or need distributed workers, switching to Celery would be the correct path.

### 3. Folder Structure
The app adheres to a clean MVC-style layout:
- `main.py`: Route definitions and dependency injection.
- `models.py`: SQLAlchemy database models.
- `schemas.py`: Pydantic validation schemas.
- `database.py`: DB engine and session handling.
- `background_tasks.py`: Async worker logic and mock SOPs.
- `logger.py`: Custom structured JSON logger.

## Setup & Run Instructions

### Prerequisites
- Python 3.9+

### 1. Install Dependencies
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the Application
```bash
uvicorn app.main:app --reload
```
The server will start on `http://127.0.0.1:8000`.

### 3. API Documentation & Testing
You can interact with the API directly via the auto-generated Swagger UI:
- **Swagger Docs:** `http://127.0.0.1:8000/docs`

Additionally, a complete `.http` file is provided in `tests/test_api.http` with example payloads for all 5 required endpoints.

## Known Limitations
- Background tasks run in the primary event loop. If the server crashes during execution, the task state is lost (unlike Celery which persists state in a broker).
- Follow-ups currently only update status/history; a real implementation would likely involve a scheduled cron-job (e.g., Celery Beat or APScheduler) to dispatch the outbound message at the specific delayed time.
