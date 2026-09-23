from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.auth.jwt_handler import get_current_user
from backend.schemas.reminder_schema import (
    ReminderCreate,
    ReminderUpdate,
    ReminderResponse,
)
from backend.services.reminder_service import (
    create_reminder,
    get_reminders,
    get_reminder,
    update_reminder,
    delete_reminder,
)

router = APIRouter(
    prefix="/reminders",
    tags=["Reminders"]
)


# ==========================
# Create Reminder
# ==========================
@router.post("/", response_model=ReminderResponse)
def create_new_reminder(
    reminder: ReminderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return create_reminder(
        db=db,
        user_id=current_user.id,
        title=reminder.title,
        reminder_time=reminder.reminder_time,
    )


# ==========================
# Get All Reminders
# ==========================
@router.get("/")
def get_all_reminders(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    reminders = get_reminders(
        db=db,
        user_id=current_user.id,
    )

    return {
        "message": "Reminders retrieved successfully",
        "reminders": reminders,
    }


# ==========================
# Get One Reminder
# ==========================
@router.get("/{reminder_id}", response_model=ReminderResponse)
def get_single_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    reminder = get_reminder(
        db=db,
        reminder_id=reminder_id,
        user_id=current_user.id,
    )

    if not reminder:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found",
        )

    return reminder


# ==========================
# Update Reminder
# ==========================
@router.put("/{reminder_id}", response_model=ReminderResponse)
def update_single_reminder(
    reminder_id: int,
    reminder: ReminderUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    updated = update_reminder(
        db=db,
        reminder_id=reminder_id,
        user_id=current_user.id,
        title=reminder.title,
        reminder_time=reminder.reminder_time,
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found",
        )

    return updated


# ==========================
# Delete Reminder
# ==========================
@router.delete("/{reminder_id}")
def delete_single_reminder(
    reminder_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    success = delete_reminder(
        db=db,
        reminder_id=reminder_id,
        user_id=current_user.id,
    )

    if not success:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found",
        )

    return {
        "message": "Reminder deleted successfully"
    }