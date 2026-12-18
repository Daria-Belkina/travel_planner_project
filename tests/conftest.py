import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.dependencies import get_current_user
from models.user import Users
from models.session import Sessions
from models.trip import Trips
from models.place import Places
from models.etl_run import EtlRun


@pytest.fixture
def db_session(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}"
    )

    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(bind=engine)

    try:
        with SessionLocal() as session:
            yield session
    finally:
        engine.dispose()


@pytest.fixture
def app():
    from app.main import app as application
    return application


@pytest.fixture
def client(app, db_session):
    def override_get_db():
        yield db_session

    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


@pytest.fixture
def user_client(client, app):
    user = Users(
        id=1,
        username="anna",
        password="12345",
        role="user"
    )

    app.dependency_overrides[get_current_user] = lambda: user

    return client



@pytest.fixture
def user_client(client, app):
    user = Users(
        id=1,
        username="anna",
        password="12345",
        role="user"
    )

    app.dependency_overrides[get_current_user] = lambda: user

    return client
