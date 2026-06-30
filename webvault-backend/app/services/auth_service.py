"""Authentication service."""

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.session import Session
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
    verify_token,
)


class AuthService:
    """Service to handle user registration, login, JWT issuance, and session management."""

    @staticmethod
    async def register(db: AsyncSession, request: RegisterRequest) -> User:
        """Register a new user."""
        # Check if email exists
        res = await db.execute(select(User).where(User.email == request.email))
        if res.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

        # Check if username exists
        res = await db.execute(select(User).where(User.username == request.username))
        if res.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken"
            )

        # Create user
        new_user = User(
            email=request.email,
            username=request.username,
            full_name=request.full_name,
            hashed_password=hash_password(request.password),
            role="user",
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        logger.info(f"Registered new user: {new_user.email}")
        return new_user

    @staticmethod
    async def login(
        db: AsyncSession, request: LoginRequest, ip: str = None, ua: str = None
    ) -> TokenResponse:
        """Authenticate user and issue tokens."""
        res = await db.execute(select(User).where(User.email == request.email))
        user = res.scalar_one_or_none()

        if not user or not verify_password(request.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated"
            )

        # Create tokens
        token_data = {"sub": str(user.id), "role": user.role}
        access = create_access_token(token_data)
        refresh = create_refresh_token(token_data)

        # Store session
        session = Session(
            user_id=user.id,
            token_hash=hash(refresh),
            ip_address=ip,
            user_agent=ua,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        db.add(session)

        # Update last login
        user.last_login = datetime.now(timezone.utc)
        await db.commit()

        return TokenResponse(
            access_token=access, refresh_token=refresh, expires_in=3600
        )

    @staticmethod
    async def refresh(db: AsyncSession, refresh_token: str) -> TokenResponse:
        """Issue new access token using a valid refresh token."""
        payload = verify_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
            )

        user_id = payload.get("sub")
        res = await db.execute(select(User).where(User.id == user_id))
        user = res.scalar_one_or_none()

        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is invalid or inactive",
            )

        # Check if session exists and is not expired
        token_hash = str(hash(refresh_token))
        sess_res = await db.execute(
            select(Session).where(Session.token_hash == token_hash)
        )
        session = sess_res.scalar_one_or_none()

        # Generate new access token
        new_payload = {"sub": str(user.id), "role": user.role}
        access = create_access_token(new_payload)

        return TokenResponse(
            access_token=access, refresh_token=refresh_token, expires_in=3600
        )

    @staticmethod
    async def logout(db: AsyncSession, refresh_token: str):
        """Invalidate refresh token session."""
        token_hash = str(hash(refresh_token))
        res = await db.execute(select(Session).where(Session.token_hash == token_hash))
        session = res.scalar_one_or_none()
        if session:
            await db.delete(session)
            await db.commit()
