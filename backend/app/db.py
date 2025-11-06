# Here will be the database setup for the application storage

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models.models import Base
import os

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    # Create tables if they don't exist (don't drop existing data)
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    # try:
    #     engine = create_engine(DATABASE_URL)
    #     with engine.connect() as conn:
    #         conn.execute(text("SELECT 1"))
    #     print("Database connected successfully!")

    # except Exception as e:
    #     print(f"Database connection error: {e}" )