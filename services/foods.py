# ============================================================
# Foods Service Layer
# ============================================================
# Encapsulates business logic & DB access for Food entities.
#
# FUNCTIONS:
# - read_food(user_id, food_id, session) → Fetch a specific food belonging to user
# - read_all(user_id, offset, limit, session) → Paginated fetch of user’s food history
# - delete_food(user_id, food_id, session) → Remove a food entry owned by user
#
# SECURITY:
# - Enforces strict ownership → user_id must match DB record
# - Prevents leaking data across users
#
# VALIDATION:
# - Raises HTTP 404 if food not found
# - Pagination limit enforced (max 10)
#
# RESPONSE:
# - Uses FoodResponse DTO for read operations
# - DELETE returns 204 No Content (idempotent)
#
# TODO (Production Readiness):
# - [ ] Add create_food() (already exists elsewhere, centralize here)
# - [ ] Support update_food() (partial updates via PATCH)
# - [ ] Implement soft-delete with "deleted_at" instead of hard delete
# - [ ] Add caching for read_all to reduce DB load
# - [ ] Consider background tasks for heavy post-processing (e.g., image handling)
# ============================================================

from core.database import get_session
from fastapi import Query, Depends, HTTPException, Response, status, UploadFile, File
from sqlmodel import Session, select
from DTO.responses.food_response import FoodResponse
from app.models.foods import Food

# Read Food
def read_food(user_id: int, food_id: int, session: Session):
    food = session.exec(
        select(Food).where(Food.id == food_id, Food.user_id == user_id)
    ).first()
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    return FoodResponse.model_validate(food)

# Read All Foods
def read_all(
    user_id: int,
    offset: int = 0,
    limit: int = Query(default=5, le=10),
    session: Session = Depends(get_session),
):
    foods = (
        session.exec(
            select(Food)
            .where(Food.user_id == user_id)
            .order_by(Food.created_at.desc())
            .offset(offset)
            .limit(limit)
        ).all()
    )
    return [FoodResponse.model_validate(food) for food in foods]


# Delete Food
def delete_food(user_id: int, food_id: int, session: Session = Depends(get_session)):
    food = session.exec(
        select(Food).where(Food.id == food_id, Food.user_id == user_id)
    ).first()
    if not food:
        raise HTTPException(status_code=404, detail="Food not found")
    session.delete(food)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
