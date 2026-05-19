from fastapi import Header, HTTPException, Depends
from typing import Optional
from app.schemas import UserOut
from app.storage import task_storage, TaskStorage


def get_current_user(
    x_user_id: Optional[str] = Header(default=None),
    x_user_role: Optional[str] = Header(default=None),
) -> UserOut:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header is required")
    try:
        user_id = int(x_user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    role = x_user_role or "user"
    return UserOut(id=user_id, role=role)


def require_admin(current_user: UserOut = Depends(get_current_user)) -> UserOut:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def get_storage() -> TaskStorage:
    return task_storage