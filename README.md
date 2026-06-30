# WebVault – Intelligent Website Data Explorer and Search Dashboard

WebVault is a production-ready, feature-rich web scraping, AI-powered content extraction, indexing, and search dashboard. Built with a robust modern tech stack, WebVault integrates background processing, natural language analysis, full-text vector search, and clean responsive interfaces.

---

## 🚀 Tech Stack Overview

### Backend (`webvault-backend`)
- **Web Framework**: FastAPI (Asynchronous Python ASGI)
- **Database ORM**: SQLAlchemy 2.0 + Asyncpg (PostgreSQL)
- **Task Queue**: Celery + Redis (Message broker & backend)
- **Full-Text Search**: Meilisearch (Engine)
- **Local AI Inference**: Ollama (Llama 3 runtime for categorization, tagging, & summaries)
- **Scraper / Crawler**: Async Playwright with HTTPX fallback

### Frontend (`webvault-frontend`)
- **Core Framework**: Next.js 14 (App Router) + TypeScript
- **Styling**: TailwindCSS + Shadcn/ui
- **Icons**: Lucide React
- **State & Queries**: React Query & Axios

---

## 🛠️ Project Structure

```text
webvault/
├── docker-compose.yml        # Multi-container service deployment (Database, Redis, Meilisearch, Workers, API, UI)
├── .env                      # Local environment configuration
├── webvault-backend/         # FastAPI, Celery, Playwright, Database models, AI tasks, and tests
└── webvault-frontend/        # Next.js 14 Dashboard and Search UI
```

---

## 🏃 Running the Application

### Method 1: Using Docker Compose (Recommended)

To run the entire suite of services (FastAPI, Next.js, Postgres, Redis, Meilisearch, Ollama, and 4 Celery queues) in containers:

1. Clone or verify the workspace.
2. In the root directory, configure the environment variables:
   ```bash
   copy .env.example .env
   ```
3. Boot the system:
   ```bash
   docker compose up --build -d
   ```
4. **Initialize the Ollama model** inside the Ollama container:
   ```bash
   docker exec -it webvault-ollama ollama pull llama3:8b
   ```
5. Open your browser and navigate to `http://localhost:3000`.

---

### Method 2: Running Locally (Development Mode)

If you are running the services locally without Docker:

#### 1. Setup the Database and Services
Ensure PostgreSQL, Redis, and Meilisearch are running on your system.

#### 2. Run the Backend API
1. Navigate to the backend directory:
   ```bash
   cd webvault-backend
   ```
2. Activate your virtual environment and install dependencies:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run the migrations/startup database tables initialization:
   ```bash
   venv\Scripts\python.exe main.py
   ```
4. Launch the Uvicorn web server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

#### 3. Run the Celery Workers
Start individual workers for the different queues (ensure Redis is running):
```bash
# Queue for web crawling
celery -A celery_app worker -Q crawl -c 2 --loglevel=info -n crawl@%h

# Queue for data/contacts extraction
celery -A celery_app worker -Q extraction -c 4 --loglevel=info -n extraction@%h

# Queue for AI summarizer, tagger, and categorizer
celery -A celery_app worker -Q ai -c 1 --loglevel=info -n ai@%h

# Queue for search engine indexing
celery -A celery_app worker -Q index -c 2 --loglevel=info -n index@%h
```

#### 4. Run the Next.js Frontend
1. Navigate to the frontend directory:
   ```bash
   cd ../webvault-frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Launch the development server:
   ```bash
   npm run dev
   ```
4. Navigate to `http://localhost:3000` in your web browser.

---

## 🧪 Running the Backend Test Suite

A complete test suite is available inside the `webvault-backend/tests` folder, verifying authentication, crawling, contact extraction, fallback database searches, and AI summarization fallbacks.

Run the test suite using `pytest`:
```bash
cd webvault-backend
.\venv\Scripts\pytest.exe
```

All 18 unit/integration tests will execute against an in-memory SQLite database instance.
