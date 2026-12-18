from datetime import date
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import AccessError
from models.user import Users
from models.trip import Trips
from models.place import Places


router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/trip/{trip_id}/add_place")
def add_place_page(trip_id: int, request: Request, user: Users = Depends(get_current_user), db: Session = Depends(get_db), error: str | None = None):
    trip = db.scalar(select(Trips).where(Trips.id == trip_id, Trips.user_id == user.id))

    if trip is None:
        return RedirectResponse("/", status_code=302)

    return templates.TemplateResponse(
        request=request,
        name="add_place.html",
        context={
            "trip": trip,
            "error": error
        }
    )

@router.post("/trip/{trip_id}/add_place")
def add_place(trip_id: int, request: Request, name: str = Form(...), type: str = Form(...), address: str = Form(""), description: str = Form(""), visit_date: date | None = Form(None), db: Session = Depends(get_db), user: Users = Depends(get_current_user)):
    trip = db.scalar(select(Trips).where(Trips.id == trip_id, Trips.user_id == user.id))

    if trip is None:
        raise AccessError(404, "Поездка не найдена")

    name = name.strip()
    address = address.strip()
    description = description.strip()

    allowed_types = [
        "Достопримечательность",
        "Кафе",
        "Ресторан",
        "Другое"
    ]

    error = None

    if not name:
        error = "Введите название места"
    elif len(name) > 100:
        error = "Название не должно превышать 100 символов"
    elif type not in allowed_types:
        error = "Выберите допустимый тип места"
    elif len(address) > 200:
        error = "Адрес не должен превышать 200 символов"
    elif len(description) > 1000:
        error = "Описание не должно превышать 1000 символов"
    elif visit_date is not None and not (trip.start_date <= visit_date <= trip.end_date):
        error = "Дата посещения должна попадать в даты поездки"

    if error:
        return templates.TemplateResponse(
            request=request,
            name="add_place.html",
            context={
                "trip": trip,
                "user": user,
                "error": error
            },
            status_code=400
        )

    place = Places(
        trip_id=trip.id,
        name=name,
        type=type,
        address=address or None,
        description=description or None,
        visit_date=visit_date,
        visited=False
    )

    db.add(place)
    db.commit()

    return RedirectResponse(
        f"/trip/{trip_id}",
        status_code=302
    )

@router.post("/place/{place_id}/visited")
def mark_place_visited(place_id: int, user: Users = Depends(get_current_user), db: Session = Depends(get_db)):
    place = db.scalar(select(Places).join(Trips, Places.trip_id == Trips.id).where(Places.id == place_id, Trips.user_id == user.id))

    if place is None:
        return JSONResponse(
            status_code=404,
            content={"error": "Место не найдено"}
        )

    place.visited = True
    db.commit()

    return {"success": True}