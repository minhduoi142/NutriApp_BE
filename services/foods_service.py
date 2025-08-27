from core.database import get_session
from core.database import engine
from core.database import create_db_and_tables
from fastapi import APIRouter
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

def read_food(user_id: int, id: int):
    return None
def read_all_foods(user_id : int):
    return None
def upload_food_image(user_id : int, image : UploadFile = File(...)):
    return None
def delete_food( user_id : int, food_id):
    return None
