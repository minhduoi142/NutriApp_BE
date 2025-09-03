import os
from sqlmodel import select
from dotenv import load_dotenv
import google.generativeai as genai
from abc import ABC, abstractmethod
import time
from collections import defaultdict
from fastapi import HTTPException, status
from requests import Session

from app.models import users

load_dotenv()

class AIPlatform(ABC):
    @abstractmethod
    def chat(self, prompt: str) -> str:
        pass


# Gemini
class Gemini(AIPlatform):
    def __init__(self, api_key: str, system_prompt: str = None):
        self.api_key = api_key
        self.system_prompt = system_prompt
        genai.configure(api_key=self.api_key)

        self.model = genai.GenerativeModel("gemini-2.5-flash-preview-05-20")

    def chat(self, prompt: str, image_bytes: bytes | None = None) -> str:
        if self.system_prompt:
            prompt = f"{self.system_prompt}\n\n{prompt}"

        inputs = [prompt]
        if image_bytes:
            inputs.append({"mime_type": "image/png", "data": image_bytes})

        response = self.model.generate_content(inputs)

        # chỉ lấy text đầu tiên
        for part in response.candidates[0].content.parts:
            if part.text:
                return part.text

        return ""  # fallback nếu không có text
