"""
Authentication & User Data Validation Pydantic Schemas.
"""

from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Schema for new user registration."""

    email: EmailStr
    password: str = Field(min_length=8, description="User password (min 8 chars)")
    full_name: str = Field(min_length=2, description="User full name")


class LoginRequest(BaseModel):
    """Schema for user authentication request."""

    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Schema for refreshing access tokens."""

    refresh_token: str


class TokenResponse(BaseModel):
    """JWT Token Pair Response Schema."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RoleResponse(BaseModel):
    """Role DTO Schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None = None


class UserResponse(BaseModel):
    """Public User Profile DTO Schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str
    is_active: bool
    is_superuser: bool
    roles: list[RoleResponse] = []
    created_at: datetime
