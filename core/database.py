import os
from sqlmodel import  create_engine,SQLModel,Session
from core.config import settings


#hàm kết nối DB
engine = create_engine(settings.DATABASE_URL, echo=True)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    print("kết nối thành công MysQL cổng :3800")


def get_session():
    with Session(engine) as session:
        yield session