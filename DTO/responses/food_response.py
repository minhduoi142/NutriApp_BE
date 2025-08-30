from typing import Annotated, Optional
import enum
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel
from sqlmodel import Field, Session, SQLModel

#Food response DTO

class FoodResponse(BaseModel):
    image_data: bytes 
    name: str 
    kcal: float 
    burn: int 
    size: float 
    protein: float 
    carbs: float 
    fats: float 
    fiber: float
    sugar: float
