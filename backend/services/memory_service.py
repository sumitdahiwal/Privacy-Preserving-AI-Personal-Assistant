from sqlalchemy.orm import Session

from backend.models.memory import Memory


def create_memory(
    db: Session,
    user_id: int,
    content: str
):
    memory = Memory(
        user_id=user_id,
        content=content
    )

    db.add(memory)
    db.commit()
    db.refresh(memory)

    return memory


def get_user_memories(
    db: Session,
    user_id: int
):
    return (
        db.query(Memory)
        .filter(Memory.user_id == user_id)
        .order_by(Memory.created_at.desc())
        .all()
    )


def delete_memory(
    db: Session,
    user_id: int,
    memory_id: int
):
    memory = (
        db.query(Memory)
        .filter(
            Memory.id == memory_id,
            Memory.user_id == user_id
        )
        .first()
    )

    if memory is None:
        return False

    db.delete(memory)
    db.commit()

    return True