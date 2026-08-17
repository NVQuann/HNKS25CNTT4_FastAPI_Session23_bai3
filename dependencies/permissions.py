from fastapi import Depends, HTTPException, status
from dependencies.auth import get_current_user


def get_current_admin(current_user: dict = Depends(get_current_user),):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền Admin",
        )

    return current_user