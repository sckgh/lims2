"""Pydantic schemas for authentication and authorization."""

import uuid
from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    """Schema for creating a new user.

    Attributes:
        username: Unique username (3–100 chars).
        email: User email address.
        password: Password (min 8 chars).
        full_name: User's full name.
    """

    username: str = Field(..., min_length=3, max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., max_length=255)

class UserResponse(BaseModel):
    """Schema for user data returned in API responses.

    Attributes:
        id: Unique user identifier.
        username: Username.
        email: Email address.
        full_name: Full name.
        is_active: Whether the user account is active.
        is_authorised_signatory: Whether the user can sign reports.
        roles: Assigned roles.
    """

    id: uuid.UUID
    username: str
    email: str
    full_name: str
    is_active: bool
    is_authorised_signatory: bool
    roles: list["RoleResponse"] = []
    model_config = {"from_attributes": True}

class RoleResponse(BaseModel):
    """Schema for role data returned in API responses.

    Attributes:
        id: Unique role identifier.
        name: Role name.
        description: Optional role description.
    """

    id: uuid.UUID
    name: str
    description: str | None = None
    model_config = {"from_attributes": True}

class Token(BaseModel):
    """Schema for an OAuth2-compatible access token response.

    Attributes:
        access_token: The JWT access token.
        token_type: Token type (default ``bearer``).
    """

    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    """Schema for decoded JWT token payload data.

    Attributes:
        user_id: Subject user identifier.
        roles: List of role names embedded in the token.
    """

    user_id: str | None = None
    roles: list[str] = []
