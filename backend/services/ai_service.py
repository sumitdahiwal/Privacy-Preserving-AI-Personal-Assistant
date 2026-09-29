from ollama import chat
from sqlalchemy.orm import Session

from backend.models.chat import Chat
from backend.models.memory import Memory
from backend.models.document import Document
from backend.services.fl_service import route_user_query


def generate_ai_response(
    db: Session,
    user_id: int,
    message: str,
    conversation_id: int | None = None
):
    # =========================================================
    # 1. GET USER MEMORIES
    # =========================================================

    memories = (
        db.query(Memory)
        .filter(Memory.user_id == user_id)
        .order_by(Memory.created_at.asc())
        .all()
    )

    # =========================================================
    # 2. GET USER DOCUMENTS
    # =========================================================

    documents = (
        db.query(Document)
        .filter(Document.user_id == user_id)
        .order_by(Document.created_at.asc())
        .all()
    )

    # =========================================================
    # 3. GET CURRENT CONVERSATION
    # =========================================================

    if conversation_id is not None:

        previous_chats = (
            db.query(Chat)
            .filter(
                Chat.user_id == user_id,
                Chat.conversation_id == conversation_id
            )
            .order_by(Chat.created_at.asc())
            .all()
        )

    else:
        previous_chats = []

    # =========================================================
    # 4. BUILD SYSTEM CONTEXT (WITH FEDERATED INTENT ROUTING)
    # =========================================================

    try:
        detected_intent = route_user_query(message)
    except Exception:
        detected_intent = None

    system_parts = [
        "You are a privacy-preserving personal AI assistant. "
        "Answer clearly and helpfully. "
        "Use the user's saved memories and uploaded documents "
        "when they are relevant."
    ]

    if detected_intent and detected_intent["intent_label"] != "General Chat":
        system_parts.append(
            f"\n[Federated Intent Classifier]: The user's prompt is categorized as '{detected_intent['intent_label']}' (confidence: {detected_intent['confidence']*100:.1f}%). Handle this action proactively."
        )

    # =========================================================
    # 5. ADD MEMORIES
    # =========================================================

    if memories:

        memory_text = "\n".join(
            f"- {memory.content}"
            for memory in memories
        )

        system_parts.append(
            "\nSaved memories about the user:\n"
            + memory_text
        )

    # =========================================================
    # 6. ADD DOCUMENTS
    # =========================================================

    if documents:

        document_parts = []

        for document in documents:

            if not document.content:
                continue

            document_parts.append(
                f"\n--- Document: {document.filename} ---\n"
                f"{document.content}"
            )

        if document_parts:

            system_parts.append(
                "\nUploaded documents:\n"
                + "\n".join(document_parts)
            )

    # =========================================================
    # 7. CREATE OLLAMA MESSAGES
    # =========================================================

    messages = [
        {
            "role": "system",
            "content": "\n".join(system_parts)
        }
    ]

    # =========================================================
    # 8. ADD CURRENT CONVERSATION HISTORY
    # =========================================================

    for item in previous_chats:

        messages.append({
            "role": "user",
            "content": item.message
        })

        messages.append({
            "role": "assistant",
            "content": item.response
        })

    # =========================================================
    # 9. ADD CURRENT USER MESSAGE
    # =========================================================

    messages.append({
        "role": "user",
        "content": message
    })

    # =========================================================
    # 10. ASK OLLAMA
    # =========================================================

    response = chat(
        model="llama3.2",
        messages=messages
    )

    ai_response = response["message"]["content"]

    # =========================================================
    # 11. SAVE CHAT MESSAGE
    # =========================================================

    new_chat = Chat(
        user_id=user_id,
        conversation_id=conversation_id,
        message=message,
        response=ai_response
    )

    db.add(new_chat)
    db.flush()

    # =========================================================
    # 12. FIRST MESSAGE CREATES CONVERSATION ID
    # =========================================================

    if conversation_id is None:

        new_chat.conversation_id = new_chat.id

    db.commit()
    db.refresh(new_chat)

    return new_chat