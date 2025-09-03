from typing import TYPE_CHECKING, Annotated, Optional
import enum
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel

class UserRequest(SQLModel):
    access_id: str = Field(..., example="1234567890")
    email: str = Field(..., example="user@example.com")
    name: Optional[str] = Field(None, example="John Doe")
