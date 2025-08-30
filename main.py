import os
from typing import Union
from urllib.parse import urlencode

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
import httpx
from core.database import create_db_and_tables
from router import ai, food_router, user_router

app = FastAPI()



app.include_router(user_router.router)
app.include_router(food_router.router)
app.include_router(ai.router)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()
