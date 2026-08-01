"""
Authentication Business Logic Service Layer.
"""

import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.config.settings import get_settings
from backend.src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from backend.src.models.user import User
from backend.src.repositories.user import UserRepository
from backend.src.schemas.auth import LoginRequest, TokenResponse, UserCreate


class AuthService:
    """Service handling user registration, login authentication, token refresh, and authorization checks."""

    def __init__(self, session: AsyncSession) -> None:
        self.user_repo = UserRepository(session)

    async def register_user(self, user_in: UserCreate) -> User:
        """Registers a new user account if email is available."""
        existing_user = await self.user_repo.get_by_email(user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this email address already exists.",
            )

        hashed_pwd = hash_password(user_in.password)
        new_user = User(
            email=user_in.email.strip().lower(),
            hashed_password=hashed_pwd,
            full_name=user_in.full_name,
            is_active=True,
            is_superuser=False,
        )
        return await self.user_repo.create(new_user)

    async def authenticate_user(self, credentials: LoginRequest) -> TokenResponse:
        """Authenticates user credentials and issues a JWT token pair."""
        user = await self.user_repo.get_by_email(credentials.email)
        if not user or not verify_password(credentials.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password credentials.",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is deactivated.",
            )

        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        settings = get_settings()

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.security.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        """Validates refresh token and issues a new access token pair."""
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token.",
            )

        user_id_str = payload.get("sub")
        if not user_id_str:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload subject.",
            )

        user = await self.user_repo.get_by_id(uuid.UUID(user_id_str))
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account associated with token not found or inactive.",
            )

        new_access_token = create_access_token(user.id)
        new_refresh_token = create_refresh_token(user.id)
        settings = get_settings()

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=settings.security.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
