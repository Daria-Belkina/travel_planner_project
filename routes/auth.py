from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from urllib.parse import quote
from app.database import get_db
from app.auth import check_credentials, login_user, logout_user
from app.registration import register_user


router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/registration")
def register_page(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name="registration.html",
        context={"error": error}
    )

@router.post("/registration")
def register(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    error = register_user(db, username, password)
    if error:
        return RedirectResponse(
            f"/registration?error={quote(error)}",
            status_code=302
        )

    return RedirectResponse("/login", status_code=302)

@router.get("/login")
def login_page(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": error}
    )

@router.post("/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = check_credentials(db, username, password)

    if user is None:
        return RedirectResponse(
            "/login?error=Неверный логин или пароль",
            status_code=302
        )

    response = RedirectResponse("/", status_code=302)
    login_user(db, response, user)

    return response

@router.get("/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    session_id = request.cookies.get("session_id")
    response = RedirectResponse("/login", status_code=302)
    logout_user(db, response, session_id)

    return response