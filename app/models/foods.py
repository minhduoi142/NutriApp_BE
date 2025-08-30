from datetime import datetime
from typing import TYPE_CHECKING, Annotated, Optional
import enum
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import JSON
from sqlmodel import Column, Field, Relationship, SQLModel



if TYPE_CHECKING:
    from app.models.foods import Food

class Food(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int | None = Field(default=None, foreign_key="users.id")
    image_url: Optional[str] = Field(default=None, nullable=True)
    name: str = Field(index=True)
    kcal: float = Field(default=0.0, index=True)
    burn: int = Field(default=0, index=True)
    size: float = Field(default=0.0, index=True)
    protein: float = Field(default=0.0, index=True)
    carbs: float = Field(default=0.0, index=True)
    fats: float = Field(default=0.0, index=True)
    fiber: float = Field(default=0.0, index=True)
    sugar: float = Field(default=0.0, index=True)
    regions: dict | None = Field(sa_column=Column(JSON), default=None)
    created_at: datetime | None = Field(default=None, nullable= True) # type: ignore
    user: "Users" = Relationship(back_populates="foods")
