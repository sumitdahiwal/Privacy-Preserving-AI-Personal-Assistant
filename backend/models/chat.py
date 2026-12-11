from sqlalchemy import Column, Integer, ForeignKey, String, Text, DateTime
from sqlalchemy.sql import func

from backend.database import Base


class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Groups multiple messages into one conversation
    conversation_id = Column(
        Integer,
        nullable=True,
        index=True
    )

    message = Column(Text, nullable=False)

    response = Column(Text, nullable=False)

    mode = Column(String(20), nullable=False, default="private", server_default="private")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )