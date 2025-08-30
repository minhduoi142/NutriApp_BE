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

#Base

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
def create_jwt_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)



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

