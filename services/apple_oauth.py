import os
from dotenv import load_dotenv
from sqlmodel import Session, select

from app.models import users

load_dotenv()

APPLE_CLIENT_ID = os.getenv("APPLE_CLIENT_ID")
APPLE_REDIRECT_URI = os.getenv("APPLE_REDIRECT_URI")
APPLE_TEAM_ID = os.getenv("APPLE_TEAM_ID")
APPLE_KEY_ID = os.getenv("APPLE_KEY_ID")
APPLE_PRIVATE_KEY_PATH = os.getenv("APPLE_PRIVATE_KEY_PATH")

