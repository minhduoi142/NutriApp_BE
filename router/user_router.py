from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from typing_extensions import Annotated
from fastapi import APIRouter, Depends, Depends
from fastapi import Response, status
from app.models import users
from services.apple_oauth import APPLE_CLIENT_ID, APPLE_REDIRECT_URI
from services.oauth import (get_current_user, get_current_active_user)

router = APIRouter(prefix="/oauth", tags=["oauth"])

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
@router.get("/callback")
def apple_callback(code: str = None, id_token: str = None):
    return {"code": code, "id_token": id_token}

@router.post("/google/login")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    return None
@router.get("/user")
async def read_users_me(
    current_user: Annotated[users, Depends(get_current_active_user)],):
    return None