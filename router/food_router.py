
# ============================================================
# Foods Router
# ============================================================
# Handles CRUD operations for Food history.
#
# Endpoints:
# - GET   /foods/all        → List paginated food history for current user
# - GET   /foods/{food_id}  → Retrieve a specific food item
# - DELETE /foods/{food_id} → Delete a specific food item
#
# SECURITY:
# - All routes are protected → require authenticated user (via get_current_user)
# - User ID is always derived from current_user, never trusted from request body
#
# VALIDATION:
# - Pagination (offset, limit) with limit ≤ 10
# - Ownership enforced → user can only access/delete their own food records
#
# TODO (Production Readiness):
# - [ ] Add image upload endpoint (for food pictures)
# - [ ] Support update/patch food details
# - [ ] Implement soft-delete (mark as deleted instead of hard remove)
# - [ ] Add caching for frequently accessed foods
# ============================================================

from fastapi import APIRouter, Query
from sqlmodel import Session
from core.database import get_session
from fastapi import Response, status

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
import shutil, os
from DTO.requests.food_request import FoodRequest
from app.models.foods import Food
from services.foods_service import read_all, read_food
from services.oauth import get_current_user
router = APIRouter(prefix="/foods")
@router.get("/all", status_code=status.HTTP_200_OK)
def read_all_foods(user : dict = Depends(get_current_user), offset: int = 0, limit: int = Query(default=5,le = 10 ), session: Session = Depends(get_session)):
    return read_all(user["id"],offset, limit, session)
@router.get("/{food_id}", status_code=status.HTTP_200_OK)
def read_food_endpoint(
    food_id: int,
    session: Session = Depends(get_session),
    current_user: dict = Depends(get_current_user) 
):
    user_id = current_user["id"]  # truy cập ID từ đối tượng người dùng
    return read_food(user_id, food_id, session)

@router.delete("/{food_id}", status_code=status.HTTP_204_NO_CONTENT) 
def delete_food( food_id: int,user : dict = Depends(get_current_user), session: Session = Depends(get_session)):
    return delete_food(user["id"], food_id, session)

