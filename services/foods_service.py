
from core.database import get_session
from core.database import engine
from core.database import create_db_and_tables
from fastapi import APIRouter, Query
from fastapi import Response, status
from sqlmodel import Field, Session, SQLModel, create_engine
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
import shutil, os
from DTO.requests.food_request import FoodRequest
from DTO.responses.food_response import FoodResponse
from app.models.foods import Food
from typing import List
from sqlmodel import select
from fastapi import UploadFile
from fastapi import File
from pydantic import BaseModel

from services.oauth import get_current_user
def create_food(user_id: int, food: Food, session: Session):
    session.add(food)
    session.commit()
    session.refresh(food)
    return food

def read_food(user_id: int, food_id: int, session: Session):
    food = session.exec(select(Food).where(Food.id == food_id, Food.user_id == user_id)).first()
    foodResponse = FoodResponse.from_orm(food)
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    return foodResponse

def read_all(user_id : int,
             offset : int = 0,
             limit : int = Query(default=5, le=10),
             session: Session = Depends(get_session)):
    foods = session.exec(select(Food).where(Food.user_id == user_id).
                         order_by(Food.created_at.desc()).
                         offset(offset).limit(limit)).all()
    return foods

def upload_food_image(user_id : int, image : UploadFile = File(...)):
    return None
def delete_food( user_id : int, food_id: int, session: Session = Depends(get_session)):
    food = session.exec(select(Food).where(Food.id == food_id, Food.user_id == user_id)).first()
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    session.delete(food)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
