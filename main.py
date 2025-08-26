from typing import Union

from fastapi import FastAPI
from core.database import create_db_and_tables
app = FastAPI()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

