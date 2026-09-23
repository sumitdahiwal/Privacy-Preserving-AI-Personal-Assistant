from sqlalchemy.orm import Session
from backend.models.chat import Chat


# ==========================================
# Add Chat
# ==========================================

def create_chat(db: Session, user_id: int, question: str, answer: str):
    """Create a new chat record"""
    
    new_chat = Chat(
        user_id=user_id,
        question=question,
        answer=answer
    )
    
    db.add(new_chat)
    db.commit()
    db.refresh(new_chat)
    
    return new_chat


# ==========================================
# Get Chat History
# ==========================================

def get_chat_history(db: Session, user_id: int, limit: int = 50):
    """Get chat history for a user"""
    
    chats = db.query(Chat).filter(
        Chat.user_id == user_id
    ).order_by(
        Chat.created_at.desc()
    ).limit(limit).all()
    
    return chats


# ==========================================
# Get Single Chat
# ==========================================

def get_chat(db: Session, chat_id: int, user_id: int):
    """Get a specific chat"""
    
    chat = db.query(Chat).filter(
        Chat.id == chat_id,
        Chat.user_id == user_id
    ).first()
    
    return chat


# ==========================================
# Delete Chat
# ==========================================

def delete_chat(db: Session, chat_id: int, user_id: int):
    """Delete a chat"""
    
    chat = db.query(Chat).filter(
        Chat.id == chat_id,
        Chat.user_id == user_id
    ).first()
    
    if chat:
        db.delete(chat)
        db.commit()
        return True
    
    return False
