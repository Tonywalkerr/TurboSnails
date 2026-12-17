from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User


class LoginRequired(Exception):
    """Пользователь не вошел, а страница требует авторизации"""

def get_current_user(
        request: Request,
        db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """ get_current_user читает user_id из сессии. Если его нет — возвращает None."""
    user_id = request.session.get("user_id")
    if user_id is None:
        return None

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        request.session.clear()
        return None

    return user

CurrentUser = Annotated[User | None, Depends(get_current_user)]

def require_user(user: CurrentUser) -> User:
    if user is None:
        raise LoginRequired()
    return user

RequiredUser = Annotated[User, Depends(require_user)]


class AdminRequired(Exception):
    """Пользователь вошел, но у него нет прав администратора"""

def require_admin(user: RequiredUser):
    if not user.is_admin:
        raise AdminRequired()
    return user

AdminUser =  Annotated[User, Depends(require_admin)]