"""
Database engine, session factory, and declarative base for TaskFlow.

Uses SQLite for zero-setup local development. Swap SQLALCHEMY_DATABASE_URL
for a Postgres/MySQL URL in production without changing any model code.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "sqlite:///./taskflow.db"

# check_same_thread=False is required for SQLite when used with FastAPI's
# threaded request handling; it is not needed for Postgres/MySQL.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
