from pydantic import BaseModel
from datetime import datetime


class ReminderCreate(BaseModel):
    title: str
    reminder_time: datetime


class ReminderUpdate(BaseModel):
    title: str
    reminder_time: datetime


class ReminderResponse(BaseModel):
    id: int
    title: str
    reminder_time: datetime
    created_at: datetime

    class Config:
        from_attributes = True