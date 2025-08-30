from fastapi import APIRouter, Query
from sqlmodel import Session
from core.database import get_session
from fastapi import Response, status

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
import shutil, os
from DTO.requests.food_request import FoodRequest
from app.models.foods import Food
from router.user_router import get_current_user
from services.foods_service import create_food, read_all, read_food
router = APIRouter(prefix="/foods")
#list history
@router.get("/all", status_code=status.HTTP_200_OK)
def read_all_foods(user : dict = Depends(get_current_user), offset: int = 0, limit: int = Query(default=5,le = 10 ), session: Session = Depends(get_session)):
    return read_all(user["id"],offset, limit, session)
#get 1 food
@router.get("/{food_id}", status_code=status.HTTP_200_OK)
def read_food_endpoint(
    food_id: int,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user) 
):
    user_id = current_user["id"]  # truy cập ID từ đối tượng người dùng
    return read_food(user_id, food_id, session)
#upload food image

#delete 1 food in history
@router.delete("/{food_id}", status_code=status.HTTP_204_NO_CONTENT) 
def delete_food( food_id: int,user : dict = Depends(get_current_user), session: Session = Depends(get_session)):
    return delete_food(user["id"], food_id, session)

