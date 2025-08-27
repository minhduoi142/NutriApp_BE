import httpx
from app.core.config import settings

async def analyze_image(image_bytes: bytes, prompt: str) -> dict:
    headers = {"Authorization": f"Bearer {settings.MODEL_API_KEY}"}
    files = {"file": ("food.jpg", image_bytes, "image/jpeg")}
    data = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.GEMINI_API_URL,
            headers=headers,
            params={"key": settings.GEMINI_API_KEY},
            files=files,
            json=data
        )
        if response.status_code != 200:
            return {"error": response.text}
        return response.json()
