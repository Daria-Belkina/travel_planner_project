from pathlib import Path
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import create_engine

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / 'travel_planner.db'

engine = create_engine(
    f'sqlite:///{DB_PATH}',
)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()