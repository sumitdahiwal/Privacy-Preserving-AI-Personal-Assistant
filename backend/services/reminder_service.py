from sqlalchemy.orm import Session
from backend.models.reminder import Reminder


# ===============================
# Create Reminder
# ===============================
def create_reminder(db: Session, user_id: int, title: str, reminder_time):
    reminder = Reminder(
        user_id=user_id,
        title=title,
        reminder_time=reminder_time
    )

    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    return reminder


# ===============================
# Get All Reminders
# ===============================
def get_reminders(db: Session, user_id: int):
    return (
        db.query(Reminder)
        .filter(Reminder.user_id == user_id)
        .order_by(Reminder.reminder_time.asc())
        .all()
    )


# ===============================
# Get One Reminder
# ===============================
def get_reminder(db: Session, reminder_id: int, user_id: int):
    return (
        db.query(Reminder)
        .filter(
            Reminder.id == reminder_id,
            Reminder.user_id == user_id
        )
        .first()
    )


# ===============================
# Update Reminder
# ===============================
def update_reminder(
    db: Session,
    reminder_id: int,
    user_id: int,
    title: str,
    reminder_time
):
    reminder = get_reminder(db, reminder_id, user_id)

    if reminder:
        reminder.title = title
        reminder.reminder_time = reminder_time

        db.commit()
        db.refresh(reminder)

    return reminder


# ===============================
# Delete Reminder
# ===============================
def delete_reminder(db: Session, reminder_id: int, user_id: int):

    reminder = get_reminder(db, reminder_id, user_id)

    if reminder:
        db.delete(reminder)
        db.commit()
        return True

    return False