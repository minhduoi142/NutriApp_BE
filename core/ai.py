import os
from dotenv import load_dotenv

load_dotenv()
MODEL_API_KEY = os.getenv("MODEL_API_KEY")
MODEL_API_URL = os.getenv("MODEL_API_URL")

class Settings:
    MODEL_API_KEY: str = os.getenv("MODEL_API_KEY")
    MODEL_API_URL: str = os.getenv("MODEL_API_URL")

settings = Settings()
