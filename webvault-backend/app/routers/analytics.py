"""Analytics router."""

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.analytics import AnalyticsResponse
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get("/{crawl_id}", response_model=AnalyticsResponse)
async def get_analytics(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve full crawl metrics and statistics for dashboard visualizations."""
    return await AnalyticsService.get_analytics(db, crawl_id, current_user.id)
