"""
Unit Test Suite for Module 4: Authentication & Security Module.

Tests bcrypt password hashing, JWT encoding/decoding, user registration,
authentication, token refresh, and RBAC authorization.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from backend.src.models.base import Base
from backend.src.models.permission import Permission
from backend.src.models.role import Role
from backend.src.models.user import User
from backend.src.schemas.auth import LoginRequest, UserCreate
from backend.src.services.auth_service import AuthService


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory Async SQLite session for auth testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


def test_password_hashing_and_verification() -> None:
    """Verifies bcrypt password hashing generates secure hashes and verifies correctly."""
    password = "SuperSecretPassword123!"
    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_jwt_token_generation_and_decoding() -> None:
    """Verifies JWT access and refresh token generation, payload typing, and decoding."""
    user_id = "123e4567-e89b-12d3-a456-426614174000"

    access_token = create_access_token(user_id)
    access_payload = decode_token(access_token)
    assert access_payload is not None
    assert access_payload["sub"] == user_id
    assert access_payload["type"] == "access"

    refresh_token = create_refresh_token(user_id)
    refresh_payload = decode_token(refresh_token)
    assert refresh_payload is not None
    assert refresh_payload["sub"] == user_id
    assert refresh_payload["type"] == "refresh"


@pytest.mark.asyncio
async def test_user_registration_and_authentication(async_session: AsyncSession) -> None:
    """Verifies user registration, login token generation, and refresh flows."""
    auth_service = AuthService(async_session)

    # 1. Register User
    user_in = UserCreate(
        email="testuser@example.com",
        password="SecurePassword123!",
        full_name="Test User",
    )
    user = await auth_service.register_user(user_in)
    assert user.id is not None
    assert user.email == "testuser@example.com"
    assert user.is_active is True

    # 2. Authenticate User (Login)
    login_req = LoginRequest(email="testuser@example.com", password="SecurePassword123!")
    tokens = await auth_service.authenticate_user(login_req)
    assert tokens.access_token is not None
    assert tokens.refresh_token is not None
    assert tokens.token_type == "bearer"

    # 3. Refresh Access Token
    new_tokens = await auth_service.refresh_access_token(tokens.refresh_token)
    assert new_tokens.access_token is not None
    assert new_tokens.refresh_token is not None


@pytest.mark.asyncio
async def test_rbac_permissions(async_session: AsyncSession) -> None:
    """Verifies Role-Based Access Control (RBAC) permission resolution."""
    # Create permission & role
    perm = Permission(name="workflow:execute", description="Execute workflows")
    role = Role(name="Editor", description="Editor role", permissions=[perm])
    user = User(
        email="editor@example.com",
        hashed_password=hash_password("Pass123!"),
        full_name="Editor User",
        roles=[role],
    )
    async_session.add_all([perm, role, user])
    await async_session.flush()

    assert user.has_permission("workflow:execute") is True
    assert user.has_permission("admin:manage") is False
