from pydantic import BaseModel
from datetime import datetime
from typing import Optional


# ==========================================
# Chat Schemas
# ==========================================

class ChatCreate(BaseModel):
    question: str
    answer: str


class ChatResponse(BaseModel):
    id: int
    user_id: int
    question: str
    answer: str
    created_at: datetime

    class Config:
        from_attributes = True


# ==========================================
# Document Schemas
# ==========================================

class DocumentCreate(BaseModel):
    filename: str
    summary: str


class DocumentUpdate(BaseModel):
    summary: Optional[str] = None


class DocumentResponse(BaseModel):
    id: int
    user_id: int
    filename: str
    summary: str
    uploaded_at: datetime

    class Config:
        from_attributes = True


# ==========================================
# Reminder Schemas
# ==========================================

class ReminderCreate(BaseModel):
    title: str
    description: str
    reminder_time: str


class ReminderUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    reminder_time: Optional[str] = None


class ReminderStatusUpdate(BaseModel):
    status: str  # Pending, Completed, Cancelled


class ReminderResponse(BaseModel):
    id: int
    user_id: int
    title: str
    description: str
    reminder_time: str
    status: str

    class Config:
        from_attributes = True
