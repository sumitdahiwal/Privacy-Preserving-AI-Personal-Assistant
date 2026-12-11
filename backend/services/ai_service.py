import json
import os
import re
from typing import Generator

import requests
from fastapi import HTTPException
from ollama import chat
from sqlalchemy.orm import Session

from backend.config import GEMINI_API_KEY
from backend.models.chat import Chat
from backend.models.document import Document
from backend.models.memory import Memory
from backend.services.fl_service import route_user_query


GEMINI_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-3.5-flash-lite:generateContent"
)
GEMINI_STREAM_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-3.5-flash-lite:streamGenerateContent"
)

_PII_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_-]{20,}|AQ\.[0-9A-Za-z_-]{20,})\b"), "[REDACTED_KEY]"),
    (re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}(?!\d)"), "[REDACTED_PHONE]"),
    (re.compile(r"\b(?:\d[ -]*?){12,19}\b"), "[REDACTED_ID]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED_IP]"),
]


def _redact_pii(text: str) -> tuple[str, int]:
    """Mask common PII patterns before sending text to external cloud models."""
    if not text:
        return text, 0
    total = 0
    masked = text
    for pattern, replacement in _PII_PATTERNS:
        masked, n = pattern.subn(replacement, masked)
        total += n
    return masked, total


def _build_context(
    db: Session,
    user_id: int,
    message: str,
    conversation_id: int | None,
    mode: str,
    redact_pii: bool,
    share_context_in_public: bool,
) -> tuple[str, list[Chat], str, int]:
    """Assemble system prompt, conversation history, user message, and PII count."""
    include_private_context = mode != "public" or share_context_in_public

    memories = (
        db.query(Memory)
        .filter(Memory.user_id == user_id)
        .order_by(Memory.created_at.asc())
        .all()
        if include_private_context
        else []
    )

    documents = (
        db.query(Document)
        .filter(Document.user_id == user_id)
        .order_by(Document.created_at.asc())
        .all()
        if include_private_context
        else []
    )

    if conversation_id is not None:
        previous_chats = (
            db.query(Chat)
            .filter(
                Chat.user_id == user_id,
                Chat.conversation_id == conversation_id,
            )
            .order_by(Chat.created_at.asc())
            .all()
        )
    else:
        previous_chats = []

    try:
        detected_intent = route_user_query(message)
    except Exception:
        detected_intent = None

    system_parts = [
        "You are a privacy-preserving personal AI assistant. "
        "Answer clearly and helpfully. "
        "Use the user's saved memories and uploaded documents "
        "when they are relevant.\n\n"
        "Response Formatting Guidelines:\n"
        "- Start with a short, direct introduction and finish with a concise takeaway when helpful.\n"
        "- Use clear Markdown headings (##, ###) and proper spacing; avoid huge unstructured paragraphs.\n"
        "- Use clean bullet points for lists/features and numbered steps for procedures.\n"
        "- Bold key terms, definitions, and important conclusions.\n"
        "- Use well-organized Markdown tables when comparing options or concepts.\n"
        "- Use fenced code blocks with language tags and helpful comments for code.\n"
        "- Use relevant emojis sparingly (e.g., 💡, 🚀, ✅, ⚠️) for readability.\n"
        "- Keep simple questions concise rather than adding unnecessary sections."
    ]

    if detected_intent and detected_intent["intent_label"] != "General Chat":
        system_parts.append(
            f"\n[Federated Intent Classifier]: The user's prompt is categorized as "
            f"'{detected_intent['intent_label']}' (confidence: {detected_intent['confidence']*100:.1f}%). "
            "Handle this action proactively."
        )

    if memories:
        memory_text = "\n".join(f"- {memory.content}" for memory in memories)
        system_parts.append("\nSaved memories about the user:\n" + memory_text)

    if documents:
        document_parts = [
            f"\n--- Document: {document.filename} ---\n{document.content}"
            for document in documents
            if document.content
        ]
        if document_parts:
            system_parts.append("\nUploaded documents:\n" + "\n".join(document_parts))

    system_prompt = "\n".join(system_parts)
    outbound_message = message
    redacted_count = 0

    if mode == "public" and redact_pii:
        system_prompt, n_sys = _redact_pii(system_prompt)
        outbound_message, n_msg = _redact_pii(message)
        redacted_count = n_sys + n_msg

    return system_prompt, previous_chats, outbound_message, redacted_count


def _resolve_gemini_key(gemini_api_key: str | None) -> str:
    key = (gemini_api_key or "").strip() or GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise HTTPException(
            status_code=400,
            detail="Gemini API key is required for Public mode.",
        )
    return key


def _build_gemini_payload(
    system_prompt: str,
    previous_chats: list[Chat],
    message: str,
    images: list[dict] | None,
    redact_pii: bool,
) -> tuple[dict, int]:
    contents = []
    redacted_hist = 0
    for item in previous_chats:
        u_text = item.message
        a_text = item.response
        if redact_pii:
            u_text, n1 = _redact_pii(u_text)
            a_text, n2 = _redact_pii(a_text)
            redacted_hist += n1 + n2
        contents.append({"role": "user", "parts": [{"text": u_text}]})
        contents.append({"role": "model", "parts": [{"text": a_text}]})

    user_parts: list[dict] = [{"text": message}]
    for img in images or []:
        if img.get("data"):
            user_parts.append({
                "inline_data": {
                    "mime_type": img.get("mime_type") or "image/png",
                    "data": img["data"],
                }
            })

    contents.append({"role": "user", "parts": user_parts})
    return {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
    }, redacted_hist


def _build_ollama_messages(
    system_prompt: str,
    previous_chats: list[Chat],
    message: str,
    images: list[dict] | None,
) -> list[dict]:
    messages = [{"role": "system", "content": system_prompt}]
    for item in previous_chats:
        messages.append({"role": "user", "content": item.message})
        messages.append({"role": "assistant", "content": item.response})

    last_msg: dict = {"role": "user", "content": message}
    img_data = [img["data"] for img in (images or []) if img.get("data")]
    if img_data:
        last_msg["images"] = img_data
    messages.append(last_msg)
    return messages


def _extract_gemini_error(resp: requests.Response) -> str:
    detail = f"Gemini API error ({resp.status_code})"
    try:
        err_msg = resp.json().get("error", {}).get("message")
        if err_msg:
            detail = f"Gemini API error: {err_msg}"
    except ValueError:
        pass
    return detail


def _call_gemini(
    api_key: str,
    system_prompt: str,
    previous_chats: list[Chat],
    message: str,
    images: list[dict] | None = None,
    redact_pii: bool = False,
) -> str:
    """Send conversation context and user prompt to the Google Gemini API."""
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="Gemini API key is required for Public mode.",
        )

    payload, _ = _build_gemini_payload(system_prompt, previous_chats, message, images, redact_pii)

    try:
        resp = requests.post(
            GEMINI_API_URL,
            params={"key": api_key},
            json=payload,
            timeout=60,
        )
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not reach Gemini API: {exc}",
        ) from exc

    if not resp.ok:
        status = 400 if 400 <= resp.status_code < 500 else 502
        raise HTTPException(status_code=status, detail=_extract_gemini_error(resp))

    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise HTTPException(
            status_code=502,
            detail="Gemini API returned no response candidates.",
        )

    parts = candidates[0].get("content", {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    if not text:
        raise HTTPException(
            status_code=502,
            detail="Gemini API returned an empty response.",
        )
    return text


def _save_chat(
    db: Session,
    user_id: int,
    conversation_id: int | None,
    message: str,
    ai_response: str,
    mode: str,
) -> Chat:
    stored_message = message if message.strip() else "[Image]"
    new_chat = Chat(
        user_id=user_id,
        conversation_id=conversation_id,
        message=stored_message,
        response=ai_response,
        mode=mode,
    )
    db.add(new_chat)
    db.flush()

    if conversation_id is None:
        new_chat.conversation_id = new_chat.id

    db.commit()
    db.refresh(new_chat)
    return new_chat


def generate_ai_response(
    db: Session,
    user_id: int,
    message: str,
    conversation_id: int | None = None,
    mode: str = "private",
    gemini_api_key: str | None = None,
    images: list[dict] | None = None,
    redact_pii: bool = True,
    share_context_in_public: bool = True,
):
    system_prompt, previous_chats, outbound_message, _ = _build_context(
        db=db,
        user_id=user_id,
        message=message,
        conversation_id=conversation_id,
        mode=mode,
        redact_pii=redact_pii,
        share_context_in_public=share_context_in_public,
    )

    if mode == "public":
        resolved_key = _resolve_gemini_key(gemini_api_key)
        ai_response = _call_gemini(
            api_key=resolved_key,
            system_prompt=system_prompt,
            previous_chats=previous_chats,
            message=outbound_message,
            images=images,
            redact_pii=redact_pii,
        )
    else:
        messages = _build_ollama_messages(system_prompt, previous_chats, outbound_message, images)
        response = chat(model="llama3.2", messages=messages)
        ai_response = response["message"]["content"]

    return _save_chat(
        db=db,
        user_id=user_id,
        conversation_id=conversation_id,
        message=message,
        ai_response=ai_response,
        mode=mode,
    )


def _sse_event(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


def stream_ai_response(
    db: Session,
    user_id: int,
    message: str,
    conversation_id: int | None = None,
    mode: str = "private",
    gemini_api_key: str | None = None,
    images: list[dict] | None = None,
    redact_pii: bool = True,
    share_context_in_public: bool = True,
) -> Generator[str, None, None]:
    """Stream tokens from Ollama (private) or Gemini (public) as SSE events."""
    try:
        system_prompt, previous_chats, outbound_message, redacted_count = _build_context(
            db=db,
            user_id=user_id,
            message=message,
            conversation_id=conversation_id,
            mode=mode,
            redact_pii=redact_pii,
            share_context_in_public=share_context_in_public,
        )

        full_chunks: list[str] = []

        if mode == "public":
            resolved_key = _resolve_gemini_key(gemini_api_key)
            payload, redacted_hist = _build_gemini_payload(
                system_prompt,
                previous_chats,
                outbound_message,
                images,
                redact_pii=redact_pii,
            )
            redacted_count += redacted_hist

            with requests.post(
                GEMINI_STREAM_URL,
                params={"key": resolved_key, "alt": "sse"},
                json=payload,
                stream=True,
                timeout=90,
            ) as resp:
                if not resp.ok:
                    yield _sse_event({"type": "error", "detail": _extract_gemini_error(resp)})
                    return

                for raw_line in resp.iter_lines(decode_unicode=True):
                    if not raw_line or not raw_line.startswith("data:"):
                        continue
                    raw_json = raw_line[5:].strip()
                    if not raw_json or raw_json == "[DONE]":
                        continue
                    try:
                        chunk_data = json.loads(raw_json)
                    except ValueError:
                        continue
                    candidates = chunk_data.get("candidates") or []
                    if not candidates:
                        continue
                    parts = candidates[0].get("content", {}).get("parts") or []
                    for part in parts:
                        if part.get("thought"):
                            continue
                        piece = part.get("text")
                        if piece:
                            full_chunks.append(piece)
                            yield _sse_event({"type": "token", "text": piece})
        else:
            messages = _build_ollama_messages(system_prompt, previous_chats, outbound_message, images)
            try:
                for chunk in chat(model="llama3.2", messages=messages, stream=True):
                    piece = chunk.get("message", {}).get("content", "")
                    if piece:
                        full_chunks.append(piece)
                        yield _sse_event({"type": "token", "text": piece})
            except Exception as exc:
                err_text = str(exc)
                if images:
                    err_text = (
                        f"Private model error with image attachment: {err_text}. "
                        "Switch to Public mode for vision support or use a vision-capable Ollama model."
                    )
                yield _sse_event({"type": "error", "detail": err_text})
                return

        ai_response = "".join(full_chunks).strip()
        if not ai_response:
            yield _sse_event({"type": "error", "detail": "AI returned an empty response."})
            return

        saved = _save_chat(
            db=db,
            user_id=user_id,
            conversation_id=conversation_id,
            message=message,
            ai_response=ai_response,
            mode=mode,
        )

        yield _sse_event({
            "type": "done",
            "id": saved.id,
            "conversation_id": saved.conversation_id,
            "mode": saved.mode or mode,
            "redacted_count": redacted_count,
        })
    except HTTPException as exc:
        yield _sse_event({"type": "error", "detail": exc.detail})
    except Exception as exc:
        yield _sse_event({"type": "error", "detail": str(exc)})
