from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.exceptions import AccessError
from models.session import Sessions
from models.user import Users


def get_current_user(request: Request, db: Session = Depends(get_db)) -> Users:
    session_id = request.cookies.get("session_id")

    if not session_id:
        raise AccessError(401, "Необходимо войти в аккаунт")
    user_session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))

    if user_session is None:
        raise AccessError(401, "Сессия не найдена")

    return user_session.user


def get_admin_user(user: Users = Depends(get_current_user)) -> Users:
    if user.role != "admin":
        raise AccessError(
            403,
            "Недостаточно прав для выполнения действия"
        )

    return user


def require_role(role: str):
    def check_role(user: Users = Depends(get_current_user)) -> Users:
        if user.role != role:
            raise AccessError(
                403,
                "Недостаточно прав для выполнения действия"
            )

        return user

    return check_role