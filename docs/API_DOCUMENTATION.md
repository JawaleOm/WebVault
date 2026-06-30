# WebVault API Documentation

This document provides a detailed reference of all REST API endpoints available in the WebVault system.

The default local API base URL is: `http://localhost:8000/api/v1`

---

## 🔒 Authentication API (`/auth`)

All endpoints under `/auth` manage registration, session login, JWT refresh tokens, and user profile metadata.

### 1. Register User
- **Method**: `POST`
- **Path**: `/auth/register`
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "username": "username",
    "password": "Password123!",
    "full_name": "John Doe"
  }
  ```
- **Response** (201 Created):
  ```json
  {
    "id": "c3c53508-877f-4d98-a39e-ff4e68797a2e",
    "email": "user@example.com",
    "username": "username",
    "full_name": "John Doe",
    "role": "user",
    "is_active": true,
    "plan": "free",
    "crawl_quota": 10,
    "crawls_used": 0,
    "created_at": "2026-06-30T11:43:51.968000Z"
  }
  ```

### 2. Login User
- **Method**: `POST`
- **Path**: `/auth/login`
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "Password123!"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "refresh_token": "eyJhbGciOiJIUzI1Ni...",
    "token_type": "bearer",
    "user": {
      "id": "c3c53508-877f-4d98-a39e-ff4e68797a2e",
      "email": "user@example.com",
      "username": "username",
      "role": "user"
    }
  }
  ```

### 3. Refresh Access Token
- **Method**: `POST`
- **Path**: `/auth/refresh`
- **Request Body**:
  ```json
  {
    "refresh_token": "eyJhbGciOiJIUzI1Ni..."
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1Ni...",
    "refresh_token": "eyJhbGciOiJIUzI1Ni...",
    "token_type": "bearer"
  }
  ```

### 4. Fetch User Details (`/me`)
- **Method**: `GET`
- **Path**: `/auth/me`
- **Headers**:
  - `Authorization: Bearer <access_token>`
- **Response** (200 OK): Returns user model.

---

## 🕸️ Crawling API (`/crawl`)

Manage web crawling, BFS parameters, dynamic page content retrieval, and extracted contacts, keywords, and PDFs.

### 1. Start Crawl Job
- **Method**: `POST`
- **Path**: `/crawl` (or `/crawl/start` alias)
- **Headers**:
  - `Authorization: Bearer <access_token>`
- **Request Body**:
  ```json
  {
    "url": "https://example.com",
    "crawl_depth": 2,
    "max_pages": 100,
    "respect_robots": true,
    "follow_external_links": false,
    "include_pdfs": true,
    "include_images": true,
    "project_id": "a9a3b900-58f0-4ea2-b883-9b16e45137cd"
  }
  ```
- **Response** (202 Accepted):
  ```json
  {
    "crawl_id": "8e6c0c4a-f686-4d80-8113-882eb758aey9",
    "status": "queued",
    "celery_task_id": "mocked-celery-task-id",
    "message": "Crawl job queued successfully"
  }
  ```

### 2. List Crawls
- **Method**: `GET`
- **Path**: `/crawl`
- **Query Parameters**:
  - `page` (default: 1)
  - `page_size` (default: 10)
- **Response** (200 OK):
  ```json
  {
    "crawls": [ ... ],
    "total": 1,
    "page": 1,
    "page_size": 10
  }
  ```

### 3. Get Crawl Details
- **Method**: `GET`
- **Path**: `/crawl/{crawl_id}`
- **Response** (200 OK): Detailed metadata about crawl status, speeds, and execution counters.

### 4. Get Live Status (Redis Cache)
- **Method**: `GET`
- **Path**: `/crawl/{crawl_id}/status`
- **Response** (200 OK): Realtime BFS stats, depth level, elapsed time, and current URL scan progress.

### 5. Stop/Cancel Crawl
- **Method**: `POST`
- **Path**: `/crawl/{crawl_id}/cancel` (or `/crawl/{crawl_id}/stop` alias)
- **Response** (204 No Content): revokes the active Celery worker thread and marks the status as `cancelled`.

### 6. Restart Crawl Job
- **Method**: `POST`
- **Path**: `/crawl/{crawl_id}/restart`
- **Response** (202 Accepted): Creates a new crawl job duplicating the configuration parameters of the requested ID.

### 7. Retrieve Crawl-specific Extracted Data
- **GET** `/crawl/{crawl_id}/pages` - Paginated extracted page text.
- **GET** `/crawl/{crawl_id}/images` - Extracted images, alt text, dimensions.
- **GET** `/crawl/{crawl_id}/pdfs` - Extracted PDF links and sizes.
- **GET** `/crawl/{crawl_id}/contacts` - Extracted support emails, phone numbers, social handles.
- **GET** `/crawl/{crawl_id}/keywords` - Extracted keyword tag metrics and counts.
- **GET** `/crawl/{crawl_id}/tables` - Structured tabular data extracted from markdown parsed HTML.

---

## 🔍 Search API (`/search`)

Perform vector and full-text keyword searches across index tables.

### 1. Perform Global Search
- **Method**: `POST`
- **Path**: `/search`
- **Request Body**:
  ```json
  {
    "query": "pricing",
    "crawl_id": "8e6c0c4a-f686-4d80-8113-882eb758aey9",
    "filters": {
      "ai_category": ["product", "documentation"]
    },
    "page_number": 1,
    "page_size": 10
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "query": "pricing",
    "total_hits": 1,
    "processing_time_ms": 15.2,
    "results": [
      {
        "id": "e3a890a2-2580-4cf8-8422-9018ca83d47d",
        "type": "page",
        "url": "https://example.com/pricing",
        "title": "Pricing & Plans",
        "snippet": "We offer flexible enterprise pricing and professional SaaS crawl limits...",
        "highlights": { "full_text": ["We offer flexible <em>pricing</em>..."] },
        "ai_category": "product",
        "ai_tags": ["pricing", "billing"],
        "score": 0.9,
        "crawled_at": "2026-06-30T11:43:51.968000Z"
      }
    ]
  }
  ```

---

## 📊 Analytics & Reports (`/analytics`, `/reports`, `/export`)

Query global dashboard counts and trigger files downloads.

### 1. Dashboard Global Stats
- **Method**: `GET`
- **Path**: `/analytics` (or `/analytics/summary`)
- **Response** (200 OK): Dynamic charts payload containing count distributions of document formats, keyword clouds, and crawl times.

### 2. Request Report
- **Method**: `POST`
- **Path**: `/reports`
- **Request Body**:
  ```json
  {
    "crawl_id": "8e6c0c4a-f686-4d80-8113-882eb758aey9",
    "format": "pdf"
  }
  ```
- **Response** (200 OK): Returns report download link or direct path.

### 3. File Exports
- **Method**: `POST`
- **Path**: `/export`
- **Request Body**: Format choice (`csv`, `xlsx`, `json`, `zip`).
- **Response** (200 OK): Streams the generated binary spreadsheet, document, or compression archive directly.

---

## ⚙️ System Status

### 1. Live Health Check
- **Method**: `GET`
- **Path**: `/api/health` (Root endpoint)
- **Response** (200 OK):
  ```json
  {
    "status": "healthy",
    "database": "healthy",
    "redis": "healthy",
    "meilisearch": "healthy",
    "ollama": "healthy",
    "storage": "healthy",
    "service": "WebVault API",
    "version": "1.0.0"
  }
  ```
