from fastapi import APIRouter, Depends
from dependencies.auth import get_current_user
from models.schemas import UserResponse

router = APIRouter(prefix="/users",tags=["Users"],)

@router.get("/me",response_model=UserResponse,)
def get_my_information(current_user: dict = Depends(get_current_user),):
    return current_user