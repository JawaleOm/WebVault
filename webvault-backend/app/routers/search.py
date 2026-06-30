"""Search router."""

from typing import List

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.search import SearchHistoryItem, SearchRequest, SearchResponse
from app.services.search_service import SearchService

router = APIRouter()


@router.post("", response_model=SearchResponse)
async def search(
    request: SearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Full-text or semantic search across crawl datasets."""
    return await SearchService.search(db, current_user.id, request)


@router.get("/history", response_model=List[SearchHistoryItem])
async def get_search_history(
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve user's search history."""
    return await SearchService.get_history(db, current_user.id, limit)


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
async def clear_search_history(
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Clear all search history logs for the user."""
    await SearchService.clear_history(db, current_user.id)
