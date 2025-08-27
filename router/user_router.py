from fastapi.security import OAuth2PasswordRequestForm
from typing_extensions import Annotated
from fastapi import APIRouter, Depends, Depends
from fastapi import Response, status
from app.models import users
from services.oauth import (get_current_user, get_current_active_user)

router = APIRouter(prefix="/oauth", tags=["oauth"])


@router.post("/login")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    return None
@router.get("/user")
async def read_users_me(
    current_user: Annotated[users, Depends(get_current_active_user)],):
    return None