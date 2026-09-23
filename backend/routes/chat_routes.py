from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.auth.jwt_handler import get_current_user
from backend.schemas.chat_schema import ChatCreate, ChatResponse
from backend.services.chat_service import (
    create_chat,
    get_chat_history,
    get_chat,
    delete_chat
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
def create_new_chat(
    chat: ChatCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    new_chat = create_chat(
        db=db,
        user_id=current_user.id,
        question=chat.question,
        answer=chat.answer
    )

    return new_chat


@router.get("/history")
def get_history(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    chats = get_chat_history(
        db=db,
        user_id=current_user.id,
        limit=limit
    )

    return {
        "message": "Chat history retrieved",
        "chats": chats
    }


@router.get("/{chat_id}", response_model=ChatResponse)
def get_single_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    chat = get_chat(
        db=db,
        chat_id=chat_id,
        user_id=current_user.id
    )

    if not chat:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    return chat


@router.delete("/{chat_id}")
def delete_single_chat(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    success = delete_chat(
        db=db,
        chat_id=chat_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    return {
        "message": "Chat deleted successfully"
    }