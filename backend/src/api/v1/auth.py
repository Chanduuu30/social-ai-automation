"""
Authentication REST API Controllers & Endpoints.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.auth import (
    LoginRequest,
    RefreshTokenRequest,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from backend.src.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user account",
)
async def register(
    user_in: UserCreate,
    session: AsyncSession = Depends(get_async_session),
) -> User:
    """Creates a new user account with unique email validation."""
    service = AuthService(session)
    return await service.register_user(user_in)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate user & obtain JWT token pair",
)
async def login(
    credentials: LoginRequest,
    session: AsyncSession = Depends(get_async_session),
) -> TokenResponse:
    """Authenticates email and password, issuing access and refresh JWT tokens."""
    service = AuthService(session)
    return await service.authenticate_user(credentials)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token using valid refresh token",
)
async def refresh_token(
    payload: RefreshTokenRequest,
    session: AsyncSession = Depends(get_async_session),
) -> TokenResponse:
    """Validates refresh token and issues a fresh access token pair."""
    service = AuthService(session)
    return await service.refresh_access_token(payload.refresh_token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current authenticated user profile",
)
async def get_me(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Returns currently authenticated user profile and roles."""
    return current_user


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Logout user session",
)
async def logout(
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Logs out user session."""
    return {"message": "Successfully logged out user session."}
