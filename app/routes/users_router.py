from fastapi import APIRouter
from app.database import session
from app.models.user import User
from app.models.journal_entry import JournalEntry
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import func

router = APIRouter()


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None


class UpdatePasswordRequest(BaseModel):
    current_password: str
    new_password: str
    confirm_password: str


@router.get("/users/profile/{user_id}")
def get_user_profile(user_id: int):
    db = session()
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"success": False, "message": "User not found"}

    total_entries = db.query(JournalEntry).filter(
        JournalEntry.user_id == user_id
    ).count()

    # Count distinct days journaled
    days_journaled = db.query(
        func.count(func.distinct(JournalEntry.entry_date))
    ).filter(JournalEntry.user_id == user_id).scalar() or 0

    return {
        "success": True,
        "user_id": user.id,
        "name": user.name,
        "email": user.email,
        "total_entries": total_entries,
        "days_journaled": days_journaled
    }


@router.put("/users/profile/{user_id}")
def update_user_profile(user_id: int, request: UpdateProfileRequest):
    db = session()
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"success": False, "message": "User not found"}

    if request.email:
        existing = db.query(User).filter(
            User.email == request.email,
            User.id != user_id
        ).first()
        if existing:
            return {"success": False, "message": "Email already in use"}
        user.email = request.email

    if request.name:
        user.name = request.name

    db.commit()
    db.refresh(user)

    return {
        "success": True,
        "message": "Profile updated successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }


@router.put("/users/password/{user_id}")
def update_user_password(user_id: int, request: UpdatePasswordRequest):
    db = session()
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"success": False, "message": "User not found"}

    if user.password != request.current_password:
        return {"success": False, "message": "Current password is incorrect"}

    if request.new_password != request.confirm_password:
        return {"success": False, "message": "Passwords do not match"}

    if len(request.new_password) < 6:
        return {"success": False, "message": "Password too short (minimum 6 characters)"}

    user.password = request.new_password
    db.commit()

    return {"success": True, "message": "Password changed successfully"}
