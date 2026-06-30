"""WebVault – FastAPI Application Entry Point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, engine
from app.middleware import setup_middleware
from app.routers import (
    admin,
    analytics,
    auth,
    crawl,
    export,
    reports,
    search,
    users,
    websocket,
)
from app.utils.logger import setup_logger

setup_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    from app.database import engine
    from app.models import (
        contact,
    )
    from app.models import (  # noqa: F401 – ensure all models are registered
        crawl as crawl_model,
    )
    from app.models import (
        image,
        keyword,
        link,
        log,
        page,
        pdf_file,
        project,
        report,
        search_history,
        search_index,
        session,
        tables_data,
        user,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="WebVault API",
    description="Intelligent Website Data Explorer and Search Dashboard",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# ─── Middleware ───
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
setup_middleware(app)

# ─── API Routers ───
api_prefix = "/api/v1"
app.include_router(auth.router, prefix=f"{api_prefix}/auth", tags=["Authentication"])
app.include_router(crawl.router, prefix=f"{api_prefix}/crawl", tags=["Crawling"])
app.include_router(search.router, prefix=f"{api_prefix}/search", tags=["Search"])
app.include_router(
    analytics.router, prefix=f"{api_prefix}/analytics", tags=["Analytics"]
)
app.include_router(reports.router, prefix=f"{api_prefix}/reports", tags=["Reports"])
app.include_router(export.router, prefix=f"{api_prefix}/export", tags=["Export"])
app.include_router(users.router, prefix=f"{api_prefix}/users", tags=["Users"])
app.include_router(admin.router, prefix=f"{api_prefix}/admin", tags=["Admin"])
app.include_router(websocket.router, prefix=f"{api_prefix}/ws", tags=["WebSocket"])


@app.get("/api/health")
async def health_check():
    """Health check endpoint checking services health."""
    import os

    from sqlalchemy import select

    from app.ai.ollama_client import ollama_client
    from app.cache.redis_client import redis_client
    from app.config import settings
    from app.database import engine
    from app.search.meilisearch_client import meili_client

    # Check Database
    db_status = "healthy"
    try:
        async with engine.connect() as conn:
            await conn.execute(select(1))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    # Check Redis
    redis_status = "healthy"
    try:
        await redis_client.connect()
        if redis_client._use_mock:
            redis_status = "degraded (in-memory fallback)"
    except Exception as e:
        redis_status = f"unhealthy: {str(e)}"

    # Check Meilisearch
    meilisearch_status = "healthy" if meili_client.is_available else "unhealthy"

    # Check Ollama
    ollama_status = "healthy" if await ollama_client.is_available() else "unhealthy"

    # Check Storage Writable
    upload_dir_ok = False
    try:
        os.makedirs(settings.upload_dir, exist_ok=True)
        temp = os.path.join(settings.upload_dir, ".health_probe")
        with open(temp, "w") as f:
            f.write("probe")
        os.remove(temp)
        upload_dir_ok = True
    except Exception:
        pass

    export_dir_ok = False
    try:
        os.makedirs(settings.export_dir, exist_ok=True)
        temp = os.path.join(settings.export_dir, ".health_probe")
        with open(temp, "w") as f:
            f.write("probe")
        os.remove(temp)
        export_dir_ok = True
    except Exception:
        pass

    storage_status = "healthy" if (upload_dir_ok and export_dir_ok) else "unhealthy"

    overall_status = "healthy"
    if (
        "unhealthy" in db_status
        or "unhealthy" in redis_status
        or meilisearch_status == "unhealthy"
        or storage_status == "unhealthy"
    ):
        overall_status = "unhealthy"

    return {
        "status": overall_status,
        "database": db_status,
        "redis": redis_status,
        "meilisearch": meilisearch_status,
        "ollama": ollama_status,
        "storage": storage_status,
        "service": "WebVault API",
        "version": "1.0.0",
    }
