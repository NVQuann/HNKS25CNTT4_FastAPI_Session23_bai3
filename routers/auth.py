from fastapi import APIRouter, HTTPException, status

from core.security import create_access_token
from data.users import users
from models.schemas import LoginRequest, TokenResponse


router = APIRouter(prefix="/auth",tags=["Authentication"],)

@router.post("/login",response_model=TokenResponse,)
def login(login_data: LoginRequest):
    user = users.get(login_data.username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username hoặc password không đúng",
        )

    if user["password"] != login_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username hoặc password không đúng",
        )

    if user["is_active"] is False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hóa",
        )

    access_token = create_access_token(
        username=user["username"],
        role=user["role"],
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }