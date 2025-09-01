from typing import Annotated
import enum
from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from pydantic import BaseModel
from sqlmodel import Field, Session, SQLModel


# Food Request DTO
class FoodRequest(BaseModel):
   image : UploadFile = File(...)
