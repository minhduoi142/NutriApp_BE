# ============================================================
# OAuth Router: Google & Apple Login Flow
# ============================================================
# Handles authentication via Google and Apple using OAuth2.
# - Redirects users to provider login page
# - Handles callback with authorization code
# - Exchanges code for access/id tokens
# - Retrieves user profile
# - Persists user into DB (idempotent)
# - Issues internal JWT for app session
#
# SECURITY NOTES:
# - All client IDs / secrets must be stored in ENV variables
# - Apple client_secret must be a signed JWT (generated with private key)
# - Always validate id_token signatures in production (TODO below)
# ============================================================

import os, enum, jwt, httpx
from fastapi import APIRouter, Depends, Request, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select
from jose import JWTError
from pydantic import BaseModel
from core.database import get_session
from core import users
from services.oauth import create_jwt_token, get_or_create_user

# ============================================================
# OAuth Constants & Setup
# ============================================================
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
router = APIRouter()

class providerType(str, enum.Enum):
    GOOGLE = "google"
    APPLE = "apple"

class UserProfile(BaseModel):
    email: str
    provider: providerType

SECRET_KEY = os.getenv("APP_SECRET_KEY", "supersecret")  # TODO: use secure secret
ALGORITHM = "HS256"

# ============================================================
# Environment Config (Fail Fast)
# ============================================================
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")

APPLE_CLIENT_ID = os.getenv("APPLE_CLIENT_ID")
APPLE_CLIENT_SECRET = os.getenv("APPLE_CLIENT_SECRET")  # TODO: Generate signed JWT
APPLE_REDIRECT_URI = os.getenv("APPLE_REDIRECT_URI")

GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_ENDPOINT = "https://www.googleapis.com/oauth2/v2/userinfo"
APPLE_TOKEN_ENDPOINT = "https://appleid.apple.com/auth/token"

if not all([GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI,
            APPLE_CLIENT_ID, APPLE_CLIENT_SECRET, APPLE_REDIRECT_URI]):
    raise RuntimeError("Missing required OAuth environment variables")


# ============================================================
# JWT Verification Middleware
# ============================================================
def verify_jwt(token: str = Depends(oauth2_scheme)):
    """
    Verifies JWT issued by our backend.
    Raises HTTP 401 if invalid or expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid JWT payload")
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired JWT")


# ============================================================
# Utility: Create or Get User
# ============================================================


# ============================================================
# Utility: Issue Internal JWT
# ============================================================

# ============================================================
# Google Login Flow
# ============================================================
@router.get("/google/login")
def google_login():
    """
    Redirects to Google OAuth2 consent screen.
    Requests email & profile scopes.
    """
    query_params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent",
    }
    url = "https://accounts.google.com/o/oauth2/auth?" + "&".join([f"{k}={v}" for k, v in query_params.items()])
    return RedirectResponse(url)


@router.get("/auth/google/callback")
async def google_callback(request: Request, session: Session = Depends(get_session)):
    """
    Handles Google OAuth2 callback:
    - Exchanges code for access token
    - Fetches Google userinfo
    - Persists user
    - Issues internal JWT
    """
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Authorization code not found")

    data = {
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient() as client:
        token_response = await client.post(GOOGLE_TOKEN_ENDPOINT, data=data)
        token_data = token_response.json()
        access_token = token_data.get("access_token")
        if not access_token:
            raise HTTPException(status_code=400, detail="Failed to retrieve access token")

        headers = {"Authorization": f"Bearer {access_token}"}
        userinfo_response = await client.get(GOOGLE_USERINFO_ENDPOINT, headers=headers)
        userinfo = userinfo_response.json()

        user = get_or_create_user(session, userinfo, "google")
        jwt_token = create_jwt_token({"sub": str(user.id), "email": user.email, "provider": user.provider})

        return {"access_token": jwt_token, "token_type": "bearer", "user": {"id": user.id, "email": user.email, "name": user.name}}


# ============================================================
# Apple Login Flow
# ============================================================

@router.get("/apple/login/mock")
def apple_login_mock():
    """
    Mock Apple login flow for testing purposes.
    """
    userinfo = {
        "email": "user@example.com",
        "name": "John Doe",
        "sub": "1234567890"
    }
    get_or_create_user(Session(), userinfo, "apple")
    return {"access_token": create_jwt_token({"sub": userinfo["sub"],
                                              "email": userinfo["email"],
                                              "provider": "apple"}),
             "token_type": "bearer",
             "user": userinfo}



@router.get("/apple/login")
def apple_login():
    """
    Redirects to Apple OAuth2 consent screen.
    Requests email & name scopes.
    """
    url = (
        "https://appleid.apple.com/auth/authorize"
        f"?response_type=code id_token"
        f"&client_id={APPLE_CLIENT_ID}"
        f"&redirect_uri={APPLE_REDIRECT_URI}"
        "&scope=name email"
    )
    return RedirectResponse(url)


@router.post("/auth/apple/callback")
async def apple_callback(request: Request, session: Session = Depends(get_session)):
    """
    Handles Apple OAuth2 callback:
    - Exchanges code for tokens
    - Decodes id_token for user identity
    - Persists user
    - Issues internal JWT
    """
    form = await request.form()
    code = form.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Authorization code not found")

    data = {
        "client_id": APPLE_CLIENT_ID,
        "client_secret": APPLE_CLIENT_SECRET,  # TODO: sign with Apple private key
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": APPLE_REDIRECT_URI,
    }

    async with httpx.AsyncClient() as client:
        token_response = await client.post(APPLE_TOKEN_ENDPOINT, data=data)
        token_data = token_response.json()
        if "id_token" not in token_data:
            raise HTTPException(status_code=400, detail="Failed to retrieve id_token")

        id_token = token_data["id_token"]

        # TODO: Verify Apple's signature using JWKS
        try:
            claims = jwt.decode(id_token, options={"verify_signature": False})
        except JWTError:
            raise HTTPException(status_code=400, detail="Invalid Apple id_token")

        user = get_or_create_user(session, claims, "apple")
        jwt_token = create_jwt_token({"sub": str(user.id), "email": user.email, "provider": user.provider})

        return {"access_token": jwt_token, "token_type": "bearer", "user": {"id": user.id, "email": user.email, "name": user.name}}


# ============================================================
# TODO (for production readiness):
# ============================================================
# - [ ] Verify Google & Apple id_token signatures with provider JWKS
# - [ ] Implement refresh token storage & rotation
# - [ ] Encrypt user sensitive fields before storing in DB
# - [ ] Add logout / token revocation support
# - [ ] Add rate limiting to login endpoints
# ============================================================
