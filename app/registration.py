from sqlalchemy import select
from sqlalchemy.orm import Session
from models.user import Users
from app.auth import hash_password


def register_user(db: Session, username: str, password: str):
    username = username.strip()

    if not username:
        return "Введите логин"

    if len(username) < 3:
        return "Логин должен содержать минимум 3 символа"

    if len(username) > 30:
        return "Логин не должен превышать 30 символов"

    if not password:
        return "Введите пароль"

    if len(password) < 5:
        return "Пароль должен содержать минимум 5 символов"

    if len(password) > 100:
        return "Пароль не должен превышать 100 символов"

    user = db.scalar(
        select(Users).where(Users.username == username)
    )

    if user is not None:
        return "Пользователь с таким логином уже существует"

    new_user = Users(
        username=username,
        password=hash_password(password),
        role="user"
    )

    db.add(new_user)
    db.commit()

    return None