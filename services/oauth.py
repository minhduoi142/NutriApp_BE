# ============================================================
# Auth & Security Utilities
# ============================================================
# Provides authentication, JWT handling, and rate-limiting logic.
#
# FEATURES:
# - create_jwt_token(data): Issues signed JWT with expiration
# - verify_jwt(token): Validates JWT and extracts claims
# - get_current_user(token): Returns user info (id, email) from JWT
# - get_or_create_user(session, userinfo, provider): Idempotent user creation
# - apply_rate_limit(user_id, session): Enforces per-user request quotas
#
# SECURITY:
# - JWT signed with SECRET_KEY, HS256 (TODO: rotate secrets & use stronger alg)
# - Token payload should always include `sub` (user_id) for ownership checks
# - Rate limit separated for free vs premium users
#
# CONFIGURATION:
# - Secrets & limits pulled from ENV variables:
#   * SECRET_KEY
#   * AUTH_RATE_LIMIT, AUTH_TIME_WINDOW_SECONDS
#   * PREMIUM_RATE_LIMIT, PREMIUM_TIME_WINDOW_SECONDS
#
# RATE LIMITING STRATEGY:
# - Sliding window stored in in-memory defaultdict[user_id] → [timestamps]
# - Free users: stricter limits (AUTH_* vars)
# - Premium users: relaxed limits (PREMIUM_* vars)
#
# TODO (Production Readiness):
# - [ ] Replace in-memory rate limit with Redis for distributed environments
# - [ ] Add refresh token handling & revocation
# - [ ] Encrypt sensitive user data before DB persistence
# - [ ] Support multiple OAuth providers with unified ID strategy
# - [ ] Add role-based authorization (admin / premium / basic)
# ============================================================

from collections import defaultdict
from datetime import datetime, timedelta
import os
import time
from dotenv import load_dotenv
from typing_extensions import Annotated
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select
from passlib.context import CryptContext

from app.models import users
from core.database import get_session
from core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")



load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Utility: Create JWT Token
def create_jwt_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Utility: Get or Create User
def get_or_create_user(session: Session, userinfo: dict, provider: str) -> users.Users:
    """
    Finds or creates user in database.
    Ensures OAuth login is idempotent.
    """
    statement = select(users.Users).where(users.Users.email == userinfo["email"])
    user = session.exec(statement).first()
    if not user:
        user = users.Users(
            email=userinfo["email"],
            name=userinfo.get("name"),
            picture=userinfo.get("picture"),
            provider=provider,
            google_id=userinfo.get("id") if provider == "google" else None,
            apple_id=userinfo.get("sub") if provider == "apple" else None,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    return user

# Utility: Create JWT Token
def create_jwt_token(data: dict) -> str:
    """
    Issues application-level JWT.
    Payload typically includes:
    - sub (user_id)
    - email
    - provider
    """
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

# Utility: Verify JWT Token
def verify_jwt(token: str = Depends(oauth2_scheme)):
    try:
        # decode JWT
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid JWT payload"
            )
        return payload  # chứa user_id, email, role...
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired JWT"
        )

# Utility: Get Current User
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        print("Current user ID:", user_id)
        if user_id is None:
            print("User ID is None")
            raise HTTPException(status_code=401, detail="Invalid JWT")
        return {"id": user_id, "email": payload.get("email")}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired JWT")


AUTH_RATE_LIMIT = int(os.getenv("AUTH_RATE_LIMIT"))
AUTH_TIME_WINDOW_SECONDS = int(os.getenv("AUTH_TIME_WINDOW_SECONDS"))

PREMIUM_RATE_LIMIT = int(os.getenv("PREMIUM_RATE_LIMIT"))
PREMIUM_TIME_WINDOW_SECONDS = int(os.getenv("PREMIUM_TIME_WINDOW_SECONDS"))
user_requests = defaultdict(list)

# Rate Limiting
def apply_rate_limit(user_id: int, session: Session):
    statement = select(users.Users).where(users.Users.id == user_id)
    user = session.exec(statement).first()
    current_time = time.time()

    if  user.premium_user == False:
        rate_limit = AUTH_RATE_LIMIT
        time_window = AUTH_TIME_WINDOW_SECONDS
    else:
        rate_limit = PREMIUM_RATE_LIMIT
        time_window = PREMIUM_TIME_WINDOW_SECONDS

    # filter
    user_requests[user_id] = [
        t for t in user_requests[user_id] if t > current_time - time_window
    ]

    if len(user_requests[user_id]) >= rate_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please try again later.",
        )
    else:
        # debug
        current_usage = len(user_requests[user_id])
        print(f"User {user_id}: {current_usage + 1}/{rate_limit} requests used.")

    user_requests[user_id].append(current_time)
    return True

