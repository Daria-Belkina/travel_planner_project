from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_admin_user
from models.user import Users


router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/admin")
def admin_page(request: Request, user: Users = Depends(get_admin_user), db: Session = Depends(get_db)):
    users = db.scalars(select(Users).order_by(Users.id)).all()

    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "user": user,
            "users": users
        }
    )