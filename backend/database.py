import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# ============================================
# Database Configuration
# ============================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_FOLDER = os.path.join(BASE_DIR, "database")
os.makedirs(DB_FOLDER, exist_ok=True)

DB_PATH = os.path.join(DB_FOLDER, "users.db")

DATABASE_URL = f"sqlite:///{DB_PATH}"


# ============================================
# SQLAlchemy Engine
# ============================================

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# ============================================
# Session
# ============================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# ============================================
# Base Model
# ============================================

Base = declarative_base()


# ============================================
# Database Dependency
# ============================================

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()