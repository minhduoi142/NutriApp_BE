from typing import Union

from fastapi import FastAPI
from core.database import create_db_and_tables
from router import food_router, user_router

app = FastAPI()

app.include_router(user_router.router)
app.include_router(food_router.router)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

