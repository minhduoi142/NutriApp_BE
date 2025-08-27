from fastapi import APIRouter
from fastapi import Response, status
from sqlmodel import Field, Session, SQLModel, create_engine
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
import shutil, os
from DTO.requests.food_request import FoodRequest
router = APIRouter(prefix="/foods")

#get 1 food
@router.get("/", status_code=status.HTTP_200_OK)
def read_food(id : int):
    return None
#list history
@router.get("/all", status_code=status.HTTP_200_OK)
def read_all_foods():
    return None
#upload food image
@router.post("/", status_code=status.HTTP_201_CREATED)
def upload_food_image(image : FoodRequest):
    return None
#delete 1 food in history
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT) 
def delete_food(id : int):
    return Response(status_code=status.HTTP_204_NO_CONTENT)

