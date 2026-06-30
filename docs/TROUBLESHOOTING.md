# WebVault Troubleshooting Guide

This guide describes how to resolve common installation, database, background worker, or runtime issues when running the WebVault system locally.

---

## 💾 Database Issues

### 1. SQLite Locking Error (`database is locked`)
- **Cause**: SQLite does not natively support high-concurrency writes across multiple threads. If a crawler task runs eagerly in the same thread as an active FastAPI request session, or if a backend Celery task locks the SQLite database file, writes can block.
- **Resolution**:
  1. Ensure that `task_always_eager` is disabled when testing asynchronous API actions.
  2. If running Celery workers locally, configure the app to connect to **PostgreSQL** in your `.env` file rather than using the default SQLite fallback:
     ```env
     DATABASE_URL=postgresql+asyncpg://webvault:webvault_secret@localhost:5432/webvault
     DATABASE_URL_SYNC=postgresql://webvault:webvault_secret@localhost:5432/webvault
     ```
  3. Delete the local SQLite database file `webvault.db` and rebuild the tables to clear dangling threadlocks:
     ```bash
     del webvault.db
     venv\Scripts\alembic upgrade head
     ```

### 2. Alembic Migration Collisions (`table already exists`)
- **Cause**: `Base.metadata.create_all` is called on FastAPI startup to dynamically initialize SQLite databases. When running `alembic upgrade head` afterwards, Alembic assumes the database is brand new (since the `alembic_version` tracking table is missing) and tries to recreate existing tables.
- **Resolution**:
  1. Stamp the database to the latest schema revision:
     ```bash
     venv\Scripts\alembic stamp head
     ```
  2. Re-run migrations:
     ```bash
     venv\Scripts\alembic upgrade head
     ```

---

## ⚡ Redis & Celery Issues

### 1. Celery Worker Fails to Start
- **Cause**: The Redis message broker is not running or accessible.
- **Resolution**:
  1. Verify Redis is running on localhost (default port `6379`):
     ```bash
     redis-cli ping
     ```
  2. If Redis is down, WebVault will automatically run tasks *eagerly and synchronously* inside the FastAPI request process (`task_always_eager=True`). However, running the Celery daemon without a broker will fail. Close the Celery worker terminals and let the backend run in eager fallback mode.

---

## 🤖 Ollama & Meilisearch Fallbacks

### 1. Ollama Connection Timeout / Unhealthy Status
- **Cause**: Ollama is not running, or Llama 3 is not pulled.
- **Resolution**:
  1. Verify Ollama is running at `http://localhost:11434`.
  2. Pull the default Llama 3 model:
     ```bash
     ollama pull llama3
     ```
  3. If Ollama is offline, the backend's AI extractor will automatically fall back to **regex-based summarization and keyword frequency metrics**. The application will remain fully functional, and the health status will recover dynamically once Ollama is restarted.

---

## 🕸️ Scraper & Playwright Issues

### 1. Playwright Driver Initialization Crashes
- **Cause**: Playwright headless browser binaries are missing.
- **Resolution**:
  1. Install the required Chromium browser binaries:
     ```bash
     venv\Scripts\playwright install
     ```
  2. If Playwright fails due to system sandbox restrictions, WebVault will fall back automatically to an **HTTPX client session crawler** to scrape page contents.
