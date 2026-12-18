from datetime import date
from app.database import Base, engine, SessionLocal
from app.auth import hash_password
from models.user import Users
from models.session import Sessions
from models.trip import Trips
from models.place import Places
from models.etl_run import EtlRun


Base.metadata.create_all(engine)

db = SessionLocal()

try:
    if db.query(Users).first() is None:
        anna = Users(
            username="anna",
            password=hash_password("12345"),
            role="user"
        )

        admin = Users(
            username="admin",
            password=hash_password("admin123"),
            role="admin"
        )

        maria = Users(
            username="maria",
            password=hash_password("qwerty"),
            role="user"
        )

        db.add_all([anna, admin, maria])
        db.flush()

        trip1 = Trips(
            user_id=anna.id,
            title="Отдых в Италии",
            country="Италия",
            city="Рим",
            start_date=date(2027, 6, 10),
            end_date=date(2027, 6, 17),
            description="Поездка в Рим"
        )

        trip2 = Trips(
            user_id=anna.id,
            title="Поездка в Польшу",
            country="Польша",
            city="Краков",
            start_date=date(2027, 7, 1),
            end_date=date(2027, 7, 5),
            description="Знакомство с городом"
        )

        trip3 = Trips(
            user_id=maria.id,
            title="Прага",
            country="Чехия",
            city="Прага",
            start_date=date(2027, 8, 1),
            end_date=date(2027, 8, 5),
            description="Путешествие"
        )

        db.add_all([trip1, trip2, trip3])
        db.flush()

        places = [
            Places(
                trip_id=trip1.id,
                name="Колизей",
                type="Достопримечательность",
                address="Рим",
                description="Древний амфитеатр",
                visited=False
            ),
            Places(
                trip_id=trip1.id,
                name="Фонтан Треви",
                type="Достопримечательность",
                address="Рим",
                description="Известный фонтан",
                visited=False
            ),
            Places(
                trip_id=trip1.id,
                name="Кафе Roma",
                type="Кафе",
                address="Рим",
                description="Кафе в центре города",
                visited=False
            ),
            Places(
                trip_id=trip2.id,
                name="Вавель",
                type="Достопримечательность",
                address="Краков",
                description="Исторический замок",
                visited=False
            )
        ]

        db.add_all(places)
        db.commit()

finally:
    db.close()