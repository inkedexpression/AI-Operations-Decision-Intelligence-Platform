import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker , DeclarativeBase

DATABASE_URl = os.getenv("DATABASE_URL","postgresql+psycopg://localhost/brightcart")

engine = create_engine(DATABASE_URl)
SessionLocal = sessionmaker(bind=engine,autoflush=False)

class Base(DeclarativeBase):
    "all database inherit from this"
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()