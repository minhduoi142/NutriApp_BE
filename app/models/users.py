from datetime import datetime
from typing import TYPE_CHECKING, Annotated, Optional
import enum
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Relationship, Session, SQLModel




if TYPE_CHECKING:
    from app.models.users import Users
class providerType(str,enum.Enum):
        GOOGLE="google"
        APPLE="apple"

class Users(SQLModel, table=True):
        id: int | None = Field(default=None, primary_key=True)
        email:str =Field(unique=True)
        google_id:str = Field(unique=True)
        provider:providerType
        avatar:str|None
        name: Optional[str] = None
        age:  Optional[int] = None
        created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
        updated_at: datetime | None = Field(default=None, nullable=True)
        premium_user : bool = Field(default=False)
        foods:list["Food"] = Relationship(back_populates="user")
        



        