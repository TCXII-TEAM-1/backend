from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./call_center.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Get the Base class from core.models

# 1. You need the Base class for your models to inherit from
Base = declarative_base()

# 2. You MUST define get_db for your router to work
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()