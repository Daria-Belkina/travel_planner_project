import csv
from datetime import datetime, date
from pathlib import Path
from sqlalchemy.orm import Session
from app.database import BASE_DIR
from models.etl_run import EtlRun
from models.place import Places


DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_DIR = DATA_DIR / "sample"

def list_sources(user_id: int):
    sources = ["sample"]
    user_upload_dir = UPLOAD_DIR / f"user_{user_id}"

    if user_upload_dir.exists():
        for file in user_upload_dir.glob("*.csv"):
            sources.append(file.name)

    return sources

def resolve_source(source: str, user_id: int):
    if source == "sample":
        return SAMPLE_DIR / "places.csv"

    filename = Path(source).name

    if filename != source or not filename.lower().endswith(".csv"):
        raise ValueError("Некорректное имя файла")

    user_upload_dir = (UPLOAD_DIR / f"user_{user_id}").resolve()
    path = (user_upload_dir / filename).resolve()

    if path.parent != user_upload_dir or not path.is_file():
        raise ValueError("Файл не найден")

    return path


def extract_data(path: Path):
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {
            "name",
            "type",
            "address",
            "description",
            "visit_date"
        }

        if reader.fieldnames is None:
            raise ValueError("CSV-файл пустой или не содержит заголовков")

        columns = set(reader.fieldnames)

        if not required_columns.issubset(columns):
            raise ValueError("В CSV-файле отсутствуют необходимые столбцы")

        rows = list(reader)

        if not rows:
            raise ValueError("В CSV-файле нет данных")

    return rows


def transform_data(rows):
    transformed = []
    rejected = 0

    allowed_types = [
        "Достопримечательность",
        "Кафе",
        "Ресторан",
        "Другое"
    ]

    for row in rows:
        try:
            name = (row.get("name") or "").strip()
            place_type = (row.get("type") or "").strip()
            address = (row.get("address") or "").strip()
            description = (row.get("description") or "").strip()
            visit_date = (row.get("visit_date") or "").strip()

            if not name or place_type not in allowed_types:
                rejected += 1
                continue

            if len(name) > 100:
                rejected += 1
                continue

            if len(address) > 200 or len(description) > 1000:
                rejected += 1
                continue

            if visit_date:
                visit_date = date.fromisoformat(visit_date)
            else:
                visit_date = None

            transformed.append({
                "name": name,
                "type": place_type,
                "address": address or None,
                "description": description or None,
                "visit_date": visit_date
            })

        except (ValueError, TypeError):
            rejected += 1

    return transformed, rejected


def load_data(db: Session, rows, trip_id: int):
    loaded = 0

    for row in rows:
        place = Places(
            trip_id=trip_id,
            name=row["name"],
            type=row["type"],
            address=row["address"],
            description=row["description"],
            visit_date=row["visit_date"],
            visited=False
        )

        db.add(place)
        loaded += 1

    db.commit()

    return loaded


def run_etl(db: Session, path: Path, trip_id: int, user_id: int):
    run = EtlRun(
        source_filename=path.name,
        started_by_id=user_id,
        status="running"
    )

    db.add(run)
    db.commit()
    db.refresh(run)

    try:
        rows = extract_data(path)
        run.rows_extracted = len(rows)

        transformed, rejected = transform_data(rows)
        run.rows_rejected = rejected

        loaded = load_data(db, transformed, trip_id)

        run.rows_loaded = loaded
        run.status = "success"
        run.finished_at = datetime.now()

        db.commit()

    except Exception as error:
        db.rollback()

        run = db.get(EtlRun, run.id)

        run.status = "error"
        run.error = str(error)
        run.finished_at = datetime.now()

        db.commit()

    return run
