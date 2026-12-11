from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.auth.jwt_handler import get_current_user

from backend.schemas.ai_schema import (
    ChatRequest,
    ChatResponse
)

from backend.services.ai_service import generate_ai_response, stream_ai_response
from backend.models.chat import Chat


router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)


# =========================================================
# SEND MESSAGE
# =========================================================

@router.post("/chat", response_model=ChatResponse)
def chat_with_ai(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    result = generate_ai_response(
        db=db,
        user_id=current_user.id,
        message=request.message,
        conversation_id=request.conversation_id,
        mode=request.mode,
        gemini_api_key=request.gemini_api_key,
        images=[img.model_dump() for img in request.images] if request.images else None,
        redact_pii=request.redact_pii,
        share_context_in_public=request.share_context_in_public,
    )

    return ChatResponse(
        id=result.id,
        conversation_id=result.conversation_id,
        user_message=result.message,
        ai_response=result.response,
        mode=result.mode or request.mode,
    )


@router.post("/chat/stream")
def stream_chat_with_ai(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return StreamingResponse(
        stream_ai_response(
            db=db,
            user_id=current_user.id,
            message=request.message,
            conversation_id=request.conversation_id,
            mode=request.mode,
            gemini_api_key=request.gemini_api_key,
            images=[img.model_dump() for img in request.images] if request.images else None,
            redact_pii=request.redact_pii,
            share_context_in_public=request.share_context_in_public,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


# =========================================================
# GET CHAT CONVERSATIONS
# =========================================================

@router.get("/chats")
def get_chat_history(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    chats = (
        db.query(Chat)
        .filter(
            Chat.user_id == current_user.id
        )
        .order_by(
            Chat.created_at.asc()
        )
        .all()
    )

    conversations = {}

    for chat in chats:

        # Old records without conversation_id
        # are treated as their own conversation.
        conversation_id = (
            chat.conversation_id
            if chat.conversation_id is not None
            else chat.id
        )

        if conversation_id not in conversations:

            conversations[conversation_id] = {
                "id": conversation_id,
                "title": chat.message[:50],
                "messages": []
            }

        conversations[conversation_id]["messages"].append({
            "id": chat.id,
            "message": chat.message,
            "response": chat.response,
            "mode": getattr(chat, "mode", None) or "private",
            "created_at": chat.created_at
        })

    result = list(conversations.values())

    # Newest conversations first
    result.reverse()

    return {
        "message": "Chat history retrieved",
        "chats": result
    }


# =========================================================
# DELETE ENTIRE CONVERSATION
# =========================================================

@router.delete("/chats/{conversation_id}")
def delete_chat(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    chats = (
        db.query(Chat)
        .filter(
            Chat.user_id == current_user.id,
            (
                (Chat.conversation_id == conversation_id)
                |
                (
                    (Chat.conversation_id == None)
                    &
                    (Chat.id == conversation_id)
                )
            )
        )
        .all()
    )

    if not chats:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    for chat in chats:
        db.delete(chat)

    db.commit()

    return {
        "message": "Conversation deleted successfully"
    }