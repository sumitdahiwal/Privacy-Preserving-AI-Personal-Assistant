from pydantic import BaseModel
from typing import Literal, Optional


class ImageAttachment(BaseModel):
    data: str
    mime_type: str = "image/png"
    name: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None
    mode: Literal["private", "public"] = "private"
    gemini_api_key: Optional[str] = None
    images: Optional[list[ImageAttachment]] = None
    redact_pii: bool = True
    share_context_in_public: bool = True


class ChatResponse(BaseModel):
    id: int
    conversation_id: int
    user_message: str
    ai_response: str
    mode: str = "private"