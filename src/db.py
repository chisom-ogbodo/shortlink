

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import Session
import redis

from src.config import settings

DATABASE_URL = f"postgresql+psycopg://{settings.DB_USERNAME}:{settings.DB_PASSWORD}@{settings.DB_HOSTNAME}:\
    {settings.DB_PORT}/{settings.DB_NAME}"

engine: Engine = create_engine(DATABASE_URL)

redis_client = redis.Redis(
    decode_responses=True
)

def get_session():
    with Session(engine) as session:
        try:
            yield session
            session.commit()
        except: 
            session.rollback()
            raise

# def get_conn():
#     with engine.begin() as conn:
#         yield conn
        

# r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

# # test
# r.set("name", "john")
# print(r.get("name"))  # "john"