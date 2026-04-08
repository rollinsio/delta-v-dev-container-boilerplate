# =============================================================================
# Authentication Module
# =============================================================================
# Handles user registration, login, and token-based authentication.
#
# How auth works in this app:
#   1. User registers or logs in with email + password
#   2. Server verifies credentials and returns a JWT (JSON Web Token)
#   3. Frontend stores the JWT in localStorage
#   4. For protected requests, frontend sends the JWT in the Authorization header
#   5. Server decodes the JWT to identify the user
#
# What is a JWT?
#   A JWT is a signed string that contains data (like the user's ID) and an
#   expiration time. The server signs it with a secret key, so it can verify
#   the token hasn't been tampered with. The client can't forge a valid JWT
#   without knowing the secret.
# =============================================================================

import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from database import get_db
from models import User

# APIRouter groups related endpoints together. These get mounted onto the
# main app in main.py with app.include_router().
router = APIRouter()

# HTTPBearer extracts the token from the "Authorization: Bearer <token>" header.
# FastAPI uses this as a dependency — it automatically parses the header and
# returns 403 if no token is provided.
security = HTTPBearer()

# The secret key used to sign JWTs. In production, set the JWT_SECRET
# environment variable to a long, random string. Anyone with this key can
# forge valid tokens, so keep it secret!
SECRET_KEY = os.environ.get("JWT_SECRET", "dev-secret-change-me")

# HS256 = HMAC-SHA256, the most common JWT signing algorithm.
ALGORITHM = "HS256"

# How long a token stays valid. After this, the user must log in again.
TOKEN_EXPIRY_HOURS = 24


# =============================================================================
# Request/Response Schemas (Pydantic Models)
# =============================================================================
# Pydantic models define the shape of data coming in (requests) and going out
# (responses). FastAPI uses them to:
#   - Automatically validate incoming JSON
#   - Generate API documentation
#   - Return clear error messages if the data is wrong
#
# These are NOT database models — they're separate. Database models define
# table structure; Pydantic models define API contracts.
# =============================================================================

class RegisterRequest(BaseModel):
    email: EmailStr  # EmailStr validates that the string is a valid email format
    name: str
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """What gets sent back to the client. Notice password_hash is NOT here —
    we never send sensitive data to the frontend."""
    id: int
    email: str
    name: str

    # This tells Pydantic it's OK to create this model from a SQLAlchemy object
    # (which uses attributes) instead of only from a dictionary.
    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str  # The JWT string
    user: UserResponse  # User info so the frontend can display it immediately


# =============================================================================
# Password Hashing
# =============================================================================
# We use bcrypt to hash passwords. Hashing is a one-way transformation:
#   "password123" --> "$2b$12$LJ3m4ys..." (can't be reversed)
#
# When a user logs in, we hash the password they typed and compare it to the
# stored hash. bcrypt also handles "salting" — adding random data before
# hashing so two users with the same password get different hashes.
# =============================================================================

def hash_password(password: str) -> str:
    """Hash a plain-text password for storage."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    """Check if a plain-text password matches a stored hash."""
    return bcrypt.checkpw(password.encode(), password_hash.encode())


# =============================================================================
# JWT Token Helpers
# =============================================================================

def create_token(user_id: int) -> str:
    """Create a signed JWT containing the user's ID and an expiration time."""
    payload = {
        # "sub" (subject) is a standard JWT field for identifying who the
        # token belongs to. Must be a string per the JWT spec.
        "sub": str(user_id),
        # "exp" (expiration) — after this time, the token is automatically
        # rejected by jwt.decode().
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRY_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """
    FastAPI dependency that extracts and validates the JWT from the request.

    Use it in any endpoint that requires authentication:
        @router.get("/profile")
        def profile(user: User = Depends(get_current_user)):
            return user

    FastAPI's Depends() system calls this function automatically and injects
    the result (a User object) into the endpoint.
    """
    try:
        # Decode the JWT and extract the user ID. This also checks expiration.
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    # Look up the user in the database by their ID.
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


# =============================================================================
# API Endpoints
# =============================================================================

@router.post("/register", response_model=TokenResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    """
    Create a new user account.

    Receives: { email, name, password }
    Returns:  { access_token, user: { id, email, name } }
    """
    # Check if a user with this email already exists.
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create the user with a hashed password — NEVER store plain text.
    user = User(
        email=body.email,
        name=body.name,
        password_hash=hash_password(body.password),
    )
    db.add(user)       # Stage the new row
    db.commit()        # Write it to the database
    db.refresh(user)   # Reload from DB to get the auto-generated id and created_at

    # Return a token so the user is logged in immediately after registering.
    return TokenResponse(access_token=create_token(user.id), user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate an existing user.

    Receives: { email, password }
    Returns:  { access_token, user: { id, email, name } }
    """
    user = db.query(User).filter(User.email == body.email).first()

    # Use the same error message for "wrong email" and "wrong password" so
    # attackers can't tell which one was incorrect.
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return TokenResponse(access_token=create_token(user.id), user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    """
    Get the currently authenticated user's info.

    This is a "protected" endpoint — get_current_user validates the JWT.
    If the token is missing or invalid, FastAPI returns 401 before this
    function even runs.
    """
    return UserResponse.model_validate(user)
