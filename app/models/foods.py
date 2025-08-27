from typing import Annotated, Tuple
from fastapi import Depends, FastAPI, HTTPException, Query, UploadFile
from pydantic import BaseModel
from sqlmodel import Field, Session, SQLModel,Optional

class region(BaseModel):
     label: str
     coords: Tuple[int, int, int, int]  # (x1, y1, x2, y2)

class Food(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    image_data: bytes = Field(nullable=False)
    name: str = Field(index=True)
    kcal: float = Field(default=0.0, index=True)
    burn: int = Field(default=0, index=True)
    size: float = Field(default=0.0, index=True)
    protein: float = Field(default=0.0, index=True)
    carbs: float = Field(default=0.0, index=True)
    fats: float = Field(default=0.0, index=True)
    fiber: float = Field(default=0.0, index=True)
    sugar: float = Field(default=0.0, index=True)
    regions: list[region] = Field(default_factory=list)
