"""Authentication and authorization API routes.

Provides endpoints for user login, registration, and token-based
authentication using OAuth2 with JWT bearer tokens.
"""

import uuid
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lims.config import settings
from lims.database import get_db
from lims.models.auth import User
from lims.schemas.auth import UserCreate, UserResponse, Token, TokenData
from lims.services.audit_service import AuditService

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def create_access_token(data: dict) -> str:
    """Create a signed JWT access token.

    Args:
        data: Claims to encode in the token (e.g. ``{"sub": user_id}``).

    Returns:
        Encoded JWT string.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)

async def get_current_user(
    token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)
) -> User:
    """Resolve the current authenticated user from the bearer token.

    Args:
        token: OAuth2 bearer token extracted from the request header.
        db: Async database session.

    Returns:
        The authenticated User ORM instance.

    Raises:
        HTTPException: 401 if the token is invalid, expired, or the user
            is inactive or deleted.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id), User.is_deleted == False))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise credentials_exception
    return user

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    """Authenticate a user and return a JWT access token.

    Args:
        form_data: OAuth2 form containing username and password.
        db: Async database session.

    Returns:
        A Token object with the signed access token.

    Raises:
        HTTPException: 401 if the username or password is incorrect.
    """
    result = await db.execute(select(User).where(User.username == form_data.username, User.is_deleted == False))
    user = result.scalar_one_or_none()
    if not user or not pwd_context.verify(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    
    roles = [r.name for r in user.roles]
    token = create_access_token({"sub": str(user.id), "roles": roles})
    
    audit = AuditService(db)
    await audit.log_event("user_login", str(user.id), roles[0] if roles else "user", "user", str(user.id), "login")
    
    return Token(access_token=token)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user account.

    Args:
        user_in: User registration payload.
        db: Async database session.

    Returns:
        The newly created UserResponse.

    Raises:
        HTTPException: 400 if the username is already taken.
    """
    existing = await db.execute(select(User).where(User.username == user_in.username))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already registered")
    
    user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=pwd_context.hash(user_in.password),
        full_name=user_in.full_name,
    )
    db.add(user)
    await db.flush()
    
    audit = AuditService(db)
    await audit.log_event("user_registered", "system", "system", "user", str(user.id), "create")
    
    await db.refresh(user, ["roles"])
    return user

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Return the profile of the currently authenticated user.

    Args:
        current_user: The authenticated user resolved from the token.

    Returns:
        The current user as a UserResponse.
    """
    return current_user
