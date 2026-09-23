from fastapi import APIRouter, Depends

from backend.auth.jwt_handler import get_current_user

router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)


@router.get("/")
def profile(current_user=Depends(get_current_user)):

    return {
        "message": "Profile Loaded Successfully",
        "user": current_user
    }