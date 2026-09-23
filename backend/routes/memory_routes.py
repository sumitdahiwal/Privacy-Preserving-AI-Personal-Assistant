from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.auth.jwt_handler import get_current_user
from backend.models.user import User
from backend.schemas.memory_schema import (
    MemoryCreate,
    MemoryResponse
)
from backend.services.memory_service import (
    create_memory,
    get_user_memories,
    delete_memory
)


router = APIRouter(
    prefix="/memories",
    tags=["Memory"]
)


@router.post(
    "",
    response_model=MemoryResponse
)
def add_memory(
    memory: MemoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    content = memory.content.strip()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Memory content cannot be empty."
        )

    return create_memory(
        db=db,
        user_id=current_user.id,
        content=content
    )


@router.get(
    "",
    response_model=list[MemoryResponse]
)
def get_memories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_user_memories(
        db=db,
        user_id=current_user.id
    )


@router.delete(
    "/{memory_id}"
)
def remove_memory(
    memory_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    deleted = delete_memory(
        db=db,
        user_id=current_user.id,
        memory_id=memory_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Memory not found."
        )

    return {
        "message": "Memory deleted successfully."
    }