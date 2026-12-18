import hashlib
import secrets
from fastapi import Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from models.user import Users
from models.session import Sessions


def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

def check_credentials(db: Session, username: str, password: str) -> Users | None:
    user = db.scalar(select(Users).where(Users.username == username))

    if user is None:
        return None

    if user.password != hash_password(password):
        return None

    return user

def login_user(db: Session, response: Response, user: Users):
    session_id = secrets.token_hex(32)

    db.add(Sessions(session_id=session_id, user_id=user.id))
    db.commit()
    response.set_cookie(key="session_id", value=session_id, max_age=60 * 60 * 24 * 30, httponly=True, samesite="lax", secure=False)

def logout_user(db: Session, response: Response, session_id: str | None):
    if session_id:
        user_session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))

        if user_session is not None:
            db.delete(user_session)
            db.commit()

    response.delete_cookie("session_id")
