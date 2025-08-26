from typing import Annotated
import enum
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel,Optional

class providerType(str,enum.enum):
    GOOGLE:"google"
    APPLE:"apple"

class Users(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email:str =Field(unique=True)
    provider:providerType
    providerId:str
    avatar:str|None
    name: Optional[str] = None
    age:  Optional[int] = None
    avatar: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    



    