"""Admin router."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_admin_user
from app.models.user import User
from app.schemas.admin import (
    AdminLogResponse,
    AdminStatsResponse,
    AdminUserResponse,
    AdminUserUpdate,
)
from app.services.admin_service import AdminService

router = APIRouter()


@router.get("/users", response_model=List[AdminUserResponse])
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """List all registered users (Admin only)."""
    users, _ = await AdminService.list_users(db, page, page_size)
    return users


@router.patch("/users/{user_id}", response_model=AdminUserResponse)
async def update_user(
    user_id: UUID,
    request: AdminUserUpdate,
    admin_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """Modify user state/role/quota (Admin only)."""
    return await AdminService.update_user(db, user_id, request)


@router.get("/stats", response_model=AdminStatsResponse)
async def get_system_stats(
    admin_user: User = Depends(get_admin_user), db: AsyncSession = Depends(get_db)
):
    """Retrieve global platform system metrics (Admin only)."""
    return await AdminService.get_system_stats(db)


@router.get("/logs", response_model=List[AdminLogResponse])
async def list_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    admin_user: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db),
):
    """View system log entries (Admin only)."""
    logs, _ = await AdminService.list_logs(db, page, page_size)
    return logs
