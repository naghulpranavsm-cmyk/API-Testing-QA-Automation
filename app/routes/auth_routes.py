"""Registration, login and profile."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_token, current_user, unauthorized, verify_password
from app.database import get_db
from app.models import User
from app.routes.common import dump, ok
from app.routes.user_routes import add_user
from app.schemas import Login, UserCreate, UserOut

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", status_code=201)
def register(body: UserCreate, db: Session = Depends(get_db)):
    return ok(dump(UserOut, add_user(db, body)), "User registered")


@router.post("/login")
def login(body: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if user is None or not verify_password(body.password, user.password_hash):
        raise unauthorized("Invalid email or password")
    token = create_token(user.id)
    return ok({"access_token": token, "token_type": "bearer"}, "Logged in")


@router.get("/profile")
def profile(me: User = Depends(current_user)):
    return ok(dump(UserOut, me))
