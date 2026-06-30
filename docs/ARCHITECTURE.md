# WebVault Architecture & Design

This document details the system design, structural components, queue topologies, database schemas, and background execution flows of the **WebVault** Website Data Explorer platform.

---

## 🏗️ System Architecture

WebVault is built as a modular monorepo containing a FastAPI asynchronous backend, a Next.js 15 Tailwind frontend dashboard, and background workers coordinating data scraping, parsing, full-text vector indexing, and AI summarization.

```mermaid
graph TD
    UI[Next.js 15 UI Client] <--> |REST API / WebSockets| API[FastAPI Async Backend]
    API <--> |SQL Queries| DB[(PostgreSQL / SQLite)]
    API <--> |Tasks Queue| Broker{Redis Message Broker}
    Broker <--> |Jobs| CW[Celery Crawl Worker]
    Broker <--> |Extracted Content| EW[Celery Extraction Worker]
    Broker <--> |Text Summarization| AW[Celery AI Worker]
    Broker <--> |Indexes| IW[Celery Indexing Worker]
    
    CW --> |HTML Payload| EW
    EW --> |Extracted Text| AW
    EW --> |Search Content| IW
    
    AW <--> |REST API| Ollama[Ollama Local LLM]
    IW <--> |REST API| MS[Meilisearch Engine]
    
    subgraph Storage Directories
        uploads/
        exports/
    end
```

---

## 🗄️ Database Schema & Relationships

The database layer implements UUID primary keys, cascade deletions, and index optimization. The core entity relationships are shown below:

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : owns
    USERS ||--o{ CRAWLS : triggers
    PROJECTS ||--o{ CRAWLS : contains
    CRAWLS ||--o{ PAGES : extracts
    PAGES ||--o{ IMAGES : contains
    PAGES ||--o{ PDF_FILES : contains
    PAGES ||--o{ CONTACTS : contains
    PAGES ||--o{ LINKS : contains
    PAGES ||--o{ KEYWORDS : contains
    PAGES ||--o{ TABLES_DATA : contains
    
    USERS {
        uuid id PK
        string email UK
        string username UK
        string hashed_password
        string role
        boolean is_active
        string plan
        int crawl_quota
        int crawls_used
        datetime created_at
    }
    
    PROJECTS {
        uuid id PK
        uuid user_id FK
        string name
        string base_url
        string description
        datetime created_at
    }
    
    CRAWLS {
        uuid id PK
        uuid user_id FK
        uuid project_id FK
        string url
        string status
        int crawl_depth
        int max_pages
        int pages_discovered
        int pages_crawled
        datetime started_at
        datetime completed_at
    }
    
    PAGES {
        uuid id PK
        uuid crawl_id FK
        uuid user_id FK
        string url
        int status_code
        int load_time_ms
        int page_size_bytes
        string title
        string meta_description
        string full_text
        string ai_category
    }
```

---

## ⚙️ Background Workers & Celery Queue Topologies

To scale crawling and processing, background execution is separated into four specialized queues:

1. **`crawl` queue**:
   - Orchestrated by BFS crawler workers.
   - Respects `robots.txt` guidelines, manages domain constraints, processes normalizations, and obeys request cooldown delays.
   - Emits websocket/Redis pings for realtime progress monitors.
2. **`extraction` queue**:
   - Parses the html output of successfully fetched pages.
   - Extracts title, meta elements, tables, structural anchors, contacts, images, and downloads PDFs.
3. **`ai` queue**:
   - Calls the Ollama local inference API (running Llama 3 8B).
   - Summarizes long pages, extracts keywords, and tags categories.
   - Falls back gracefully to text extraction heuristics if the LLM runtime is temporarily offline.
4. **`index` queue**:
   - Synchronizes extracted page vectors and text blocks with Meilisearch to support full-text instant searches.

---

## 🛡️ Security Heuristics
- **Password Hashing**: Salted and encrypted using `bcrypt` (managed via Passlib context).
- **Session Auth**: JWT Access/Refresh token flows with dynamic middleware verifying permissions.
- **SQL Injection**: Complete parameterization via SQLAlchemy 2.0 ORM.
- **XSS & Input Guarding**: Rich Pydantic schemas validating email, URLs, and sanitizing payloads.
- **CORS**: Dynamic restriction allowing verified host domains only.
