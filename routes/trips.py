from datetime import date
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from models.user import Users
from models.trip import Trips
from models.place import Places


router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/")
def home(request: Request, user: Users = Depends(get_current_user), db: Session = Depends(get_db)):
    trips = db.scalars(select(Trips).where(Trips.user_id == user.id)).all()

    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"user": user, "trips": trips}
    )

@router.get("/add_trip")
def add_trip_page(request: Request, user: Users = Depends(get_current_user), error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name="add_trip.html",
        context={"error": error}
    )

@router.post("/add_trip")
def add_trip(request: Request, title: str = Form(...), country: str = Form(...), city: str = Form(...), start_date: date = Form(...), end_date: date = Form(...), description: str = Form(""), user: Users = Depends(get_current_user), db: Session = Depends(get_db)):
    title = title.strip()
    country = country.strip()
    city = city.strip()
    description = description.strip()

    error = None

    if not title or not country or not city:
        error = "Заполните все обязательные поля"
    elif len(title) > 100:
        error = "Название поездки не должно превышать 100 символов"
    elif len(country) > 100:
        error = "Название страны не должно превышать 100 символов"
    elif len(city) > 100:
        error = "Название города не должно превышать 100 символов"
    elif len(description) > 1000:
        error = "Описание не должно превышать 1000 символов"
    elif end_date < start_date:
        error = "Дата окончания не может быть раньше даты начала"

    if error:
        return templates.TemplateResponse(
            request=request,
            name="add_trip.html",
            context={
                "user": user,
                "error": error
            },
            status_code=400
        )

    trip = Trips(
        user_id=user.id,
        title=title,
        country=country,
        city=city,
        start_date=start_date,
        end_date=end_date,
        description=description or None
    )

    db.add(trip)
    db.commit()

    return RedirectResponse("/", status_code=302)

@router.get("/trip/{trip_id}")
def trip_page(trip_id: int, request: Request, user: Users = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.scalar(select(Trips).where(Trips.id == trip_id,Trips.user_id == user.id))

    if trip is None:
        return RedirectResponse("/", status_code=302)

    places = db.scalars(select(Places).where(Places.trip_id == trip.id)).all()

    return templates.TemplateResponse(
        request=request,
        name="trip.html",
        context={"trip": trip, "places": places, "user": user}
    )

@router.get("/trip/{trip_id}/edit")
def edit_trip_page(trip_id: int, request: Request, user: Users = Depends(get_current_user), db: Session = Depends(get_db), error: str | None = None):
    trip = db.scalar(select(Trips).where(Trips.id == trip_id, Trips.user_id == user.id))

    if trip is None:
        return RedirectResponse("/", status_code=302)

    return templates.TemplateResponse(
        request=request,
        name="edit_trip.html",
        context={"trip": trip, "error": error}
    )

@router.post("/trip/{trip_id}/edit")
def edit_trip(request: Request, trip_id: int, title: str = Form(...), country: str = Form(...), city: str = Form(...), start_date: date = Form(...), end_date: date = Form(...), description: str = Form(""), user: Users = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.scalar(select(Trips).where(Trips.id == trip_id,Trips.user_id == user.id))

    if trip is None:
        return RedirectResponse("/", status_code=302)

    title = title.strip()
    country = country.strip()
    city = city.strip()
    description = description.strip()

    error = None

    if not title or not country or not city:
        error = "Заполните все обязательные поля"
    if len(title) > 100:
        error = "Название поездки не должно превышать 100 символов"
    elif len(country) > 100:
        error = "Название страны не должно превышать 100 символов"
    elif len(city) > 100:
        error = "Название города не должно превышать 100 символов"
    elif len(description) > 1000:
        error = "Описание не должно превышать 1000 символов"
    elif end_date < start_date:
        error = "Дата окончания не может быть раньше даты начала"

    if error:
        return templates.TemplateResponse(
            request=request,
            name="edit_trip.html",
            context={
                "user": user,
                "trip": trip,
                "error": error
            },
            status_code=400
        )

    trip.title = title
    trip.country = country
    trip.city = city
    trip.start_date = start_date
    trip.end_date = end_date
    trip.description = description or None

    db.commit()

    return RedirectResponse(f"/trip/{trip_id}", status_code=302)

@router.post("/trip/{trip_id}/delete")
def delete_trip(trip_id: int, user: Users = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.scalar(select(Trips).where(Trips.id == trip_id, Trips.user_id == user.id))

    if trip is None:
        return RedirectResponse("/", status_code=302)

    places = db.scalars(select(Places).where(Places.trip_id == trip.id)).all()

    for place in places:
        db.delete(place)

    db.delete(trip)
    db.commit()

    return RedirectResponse("/", status_code=302)
