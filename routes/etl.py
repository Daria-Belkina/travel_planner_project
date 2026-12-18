import secrets
from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, UploadFile, Request, Form, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import BASE_DIR, get_db
from app.dependencies import get_current_user
from app.etl import list_sources, run_etl, resolve_source
from models.etl_run import EtlRun
from models.user import Users
from models.trip import Trips


router = APIRouter()
templates = Jinja2Templates(directory="templates")

DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"

@router.get("/etl")
def etl_page(request: Request, db: Session = Depends(get_db), user: Users = Depends(get_current_user), msg: str | None = None, error: str | None = None):
    runs = db.scalars(select(EtlRun).where(EtlRun.started_by_id == user.id).order_by(EtlRun.id.desc()).limit(20)).all()

    trips = db.scalars(select(Trips).where(Trips.user_id == user.id).order_by(Trips.id)).all()

    return templates.TemplateResponse(
        request=request,
        name="etl.html",
        context={
            "runs": runs,
            "trips": trips,
            "msg": msg,
            "error": error,
            "user": user,
            "sources": list_sources(user.id)
        }
    )

@router.post("/etl/upload")
def upload_file(file: UploadFile, user: Users = Depends(get_current_user)):
    if not file.filename:
        return RedirectResponse("/etl?error=nofile", status_code=302)

    if not file.filename.lower().endswith(".csv"):
        return RedirectResponse("/etl?error=notcsv", status_code=302)

    safe_name = Path(file.filename).name
    payload = file.file.read()

    if not payload:
        return RedirectResponse("/etl?error=empty", status_code=302)

    if len(payload) > 2 * 1024 * 1024:
        return RedirectResponse("/etl?error=big", status_code=302)

    user_upload_dir = UPLOAD_DIR / f"user_{user.id}"
    user_upload_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"{stamp}_{secrets.token_hex(4)}_{safe_name}"

    (user_upload_dir / filename).write_bytes(payload)

    return RedirectResponse(
        "/etl?msg=uploaded",
        status_code=302
    )

@router.post("/etl/run")
def etl_run(source: str = Form(...), trip_id: int = Form(...), db: Session = Depends(get_db), user: Users = Depends(get_current_user)):
    trip = db.scalar(select(Trips).where(Trips.id == trip_id, Trips.user_id == user.id))

    if trip is None:
        return RedirectResponse(
            "/etl?error=notrip",
            status_code=302
        )

    try:
        path = resolve_source(source, user.id)
        run = run_etl(
            db,
            path,
            trip_id,
            user.id
        )

    except (ValueError, OSError):
        return RedirectResponse(
            "/etl?error=source",
            status_code=302
        )

    return RedirectResponse(
        f"/etl?msg={run.status}",
        status_code=302
    )
