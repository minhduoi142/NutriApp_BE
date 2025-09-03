from datetime import datetime
from typing import Annotated, Optional
import enum
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlmodel import Field, Session, SQLModel

#Food response DTO

class FoodResponse(BaseModel):
    name: str   
    kcal: float 
    burn: int 
    size: float 
    protein: float 
    carbs: float 
    fats: float 
    fiber: float
    sugar: float
    regions: dict
    created_at: datetime 
    
    
    model_config = ConfigDict(from_attributes=True)


