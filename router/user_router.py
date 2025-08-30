import enum
from sqlmodel import select
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from flask import sessions
from pydantic import BaseModel
from requests import Session
from typing_extensions import Annotated
from fastapi import APIRouter, Depends, Depends
from fastapi import Response, status
from app.models import users
from services.apple_oauth import APPLE_CLIENT_ID, APPLE_REDIRECT_URI
from services.oauth import (create_jwt_token, get_current_user)
from jose import JWTError, JWTError, jwt
from datetime import datetime, timedelta
import os
from typing import Union
from urllib.parse import urlencode

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
import httpx
from core.database import create_db_and_tables, get_session
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


router = APIRouter()

class providerType(str,enum.Enum):
    GOOGLE="google"
    APPLE="apple"

class UserProfile(BaseModel):
    email: str
    provider: providerType

@router.get("/apple/login")
def apple_login():
    url = (
        "https://appleid.apple.com/auth/authorize"
        f"?response_type=code id_token"
        f"&client_id={APPLE_CLIENT_ID}"
        f"&redirect_uri={APPLE_REDIRECT_URI}"
        "&scope=name email"
    )
    return RedirectResponse(url)

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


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
        


GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")

if not all([GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI]):
    raise RuntimeError("Missing required Google OAuth environment variables")

GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_ENDPOINT = "https://www.googleapis.com/oauth2/v2/userinfo"

def get_or_create_user(session: Session, userinfo: dict) -> users.Users:
    statement = select(users.Users).where(users.Users.email == userinfo["email"])
    user = session.exec(statement).first()
    if not user:
        user = users.Users(
            google_id=userinfo["id"],
            email=userinfo["email"],
            name=userinfo.get("name"),
            picture=userinfo.get("picture"),
            provider="google"
        )
        session.add(user)
        session.commit()
        session.refresh(user)
    return user
@router.get("/login")
def login():
    query_params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent",
    }
    url = f"{GOOGLE_AUTH_ENDPOINT}?{urlencode(query_params)}"
    return RedirectResponse(url)
@router.get("/auth/google/callback")
async def auth_callback(request: Request, session: Session = Depends(get_session)):
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Authorization code not found")

    # exchange code -> token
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

        # 🔹 lưu / lấy user từ Postgres
        user = get_or_create_user(session, userinfo)

        # 🔹 tạo JWT từ user.id (hoặc user.google_id)
        jwt_token = create_jwt_token({
            "sub": str(user.id),   
            "email": user.email,
            "provider": user.provider
        })

        # 🔹 trả về JWT cho client
        return {
            "access_token": jwt_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
            }
        }
