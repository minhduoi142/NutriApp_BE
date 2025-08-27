from datetime import datetime, timedelta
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

#Base
def hash_password(password: str) -> str:
    return None

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return None

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    return None


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    return None

async def get_current_active_user(
    current_user: Annotated[users, Depends(get_current_user)],):
    return None