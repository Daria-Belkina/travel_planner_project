import pytest
from datetime import date
from sqlalchemy import select
from models.user import Users
from models.trip import Trips
from app.registration import register_user
from app.auth import hash_password
from app.etl import transform_data, resolve_source


def test_registration_rejects_empty_username(db_session):
    result = register_user(db_session, "   ", "12345")

    assert result == "Введите логин"

def test_registration_success(db_session):
    result = register_user(db_session, "anna", "12345")

    user = db_session.scalar(select(Users).where(Users.username == "anna"))

    assert result is None
    assert user is not None
    assert user.password == hash_password("12345")

def test_registration_rejects_duplicate_username(db_session):
    register_user(db_session, "anna", "12345")
    result = register_user(db_session, "anna", "67890")
    assert result == "Пользователь с таким логином уже существует"

def test_transform_data_valid_row():
    rows = [
        {
            "name": "Колизей",
            "type": "Достопримечательность",
            "address": "Рим",
            "description": "Исторический памятник",
            "visit_date": "2026-07-12"
        }
    ]

    transformed, rejected = transform_data(rows)

    assert len(transformed) == 1
    assert rejected == 0
    assert transformed[0]["name"] == "Колизей"
    assert transformed[0]["visit_date"] == date(2026, 7, 12)


@pytest.mark.parametrize(
    "field, value",
    [
        ("name", ""),
        ("type", "Музей"),
        ("name", "А" * 101),
        ("visit_date", "неправильная дата")
    ]
)

def test_transform_data_rejects_invalid_rows(field, value):
    row = {
        "name": "Колизей",
        "type": "Достопримечательность",
        "address": "Рим",
        "description": "",
        "visit_date": ""
    }

    row[field] = value

    transformed, rejected = transform_data([row])

    assert len(transformed) == 0
    assert rejected == 1
