from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text


# ============================================
# Database
# ============================================

from backend.database import engine, Base


# ============================================
# Import ALL models
# IMPORTANT:
# Models must be imported before create_all()
# ============================================

from backend.models.user import User
from backend.models.chat import Chat
from backend.models.memory import Memory
from backend.models.document import Document
from backend.models.reminder import Reminder


# ============================================
# Create Database Tables
# ============================================

Base.metadata.create_all(bind=engine)

with engine.begin() as conn:
    cols = [row[1] for row in conn.execute(text("PRAGMA table_info(chats)")).fetchall()]
    if "mode" not in cols:
        conn.execute(text("ALTER TABLE chats ADD COLUMN mode VARCHAR(20) NOT NULL DEFAULT 'private'"))


# ============================================
# Routes
# ============================================

from backend.routes.auth_routes import router as auth_router
from backend.routes.chat_routes import router as chat_router
from backend.routes.document_routes import router as document_router
from backend.routes.reminder_routes import router as reminder_router
from backend.routes.profile_routes import router as profile_router
from backend.routes.ai_routes import router as ai_router
from backend.routes.memory_routes import router as memory_router
from backend.routes.federated_routes import router as federated_router


# ============================================
# FastAPI App
# ============================================

app = FastAPI(
    title="Privacy-Preserving AI Personal Assistant",
    description="Backend API for a privacy-preserving AI personal assistant.",
    version="1.0.0"
)


# ============================================
# CORS
# ============================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ============================================
# Register Routers
# ============================================

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(document_router)
app.include_router(reminder_router)
app.include_router(profile_router)
app.include_router(ai_router)
app.include_router(memory_router)
app.include_router(federated_router)


# ============================================
# Root
# ============================================

@app.get("/")
def root():
    return {
        "message": "Privacy-Preserving AI Personal Assistant API is running"
    }


# ============================================
# Health Check
# ============================================

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }