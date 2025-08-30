from datetime import datetime
import json
import os
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from sqlmodel import Session
from app.models.foods import Food
from core.ai import Gemini
from core.database import get_session
from services.oauth import apply_rate_limit, get_current_user


load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
UPLOAD_DIR = os.getenv("UPLOAD_DIR")

# --- App Initialization ---
router = APIRouter(prefix="/ai")


# --- AI Configuration ---
def load_system_prompt():
    try:
        with open("src/prompts/system_prompt.md", "r") as f:
            return f.read()
    except FileNotFoundError:
        return None


system_prompt = load_system_prompt()
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable not set.")

ai_platform = Gemini(api_key=gemini_api_key, system_prompt=system_prompt)


# --- Pydantic Models ---
class ChatResponse(BaseModel):
    response: str


# --- API Endpoints ---

@router.post("/chat")
async def chat(
    prompt: str = Form(...),
    image: UploadFile = File(...),
     current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    apply_rate_limit(int(current_user["id"]), session)

    img_bytes = await image.read()

    # chỉ còn 1 giá trị trả về
    text_result = ai_platform.chat(prompt, image_bytes=img_bytes)

    if not text_result:
        raise HTTPException(status_code=500, detail="AI did not return any text.")

    try:
        parsed = json.loads(text_result)  # parse string thành dict
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="AI response is not valid JSON.")
    
    file_location = os.path.join(UPLOAD_DIR, image.filename)
    with open(file_location, "wb") as f:
        f.write(img_bytes)
    food : Food = Food(
        image_url=file_location,
        user_id=current_user["id"],
        name=parsed.get("name"),
        kcal=parsed.get("kcal"),
        burn=parsed.get("burn"),
        size=parsed.get("size"),
        protein=parsed.get("protein"),
        carbs=parsed.get("carbs"),
        fats=parsed.get("fats"),
        fiber=parsed.get("fiber"),
        sugar=parsed.get("sugar"),
        regions=parsed.get("regions"),
        created_at=datetime.utcnow()
    )
    session.add(food)
    session.commit()
    session.refresh(food)
    return food

@router.get("/")
async def root():
    return {"message": "API is running"}

from fastapi.responses import FileResponse

@router.get("/image/{filename}")
async def get_image(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path, media_type="image/jpeg")

