from datetime import datetime

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: int
    filename: str
    content: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True