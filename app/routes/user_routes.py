"""User management."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import admin_user, current_user, hash_password, require_owner
from app.database import get_db
from app.models import User
from app.routes.common import ItemId, Limit, Skip, dump, get_or_404, ok, page
from app.schemas import UserCreate, UserOut, UserUpdate

router = APIRouter(prefix="/api/users", tags=["Users"])


def add_user(db: Session, body: UserCreate, role: str = "user") -> User:
    user = User(
        name=body.name,
        email=body.email.lower(),
        role=role,
        password_hash=hash_password(body.password),
    )
    db.add(user)
    db.commit()  # A duplicate email raises IntegrityError -> 409
    return user


@router.get("", dependencies=[Depends(admin_user)])
def list_users(skip: Skip = 0, limit: Limit = 20, db: Session = Depends(get_db)):
    return page(db, User, UserOut, skip, limit)


@router.post("", status_code=201, dependencies=[Depends(admin_user)])
def create_user(body: UserCreate, db: Session = Depends(get_db)):
    return ok(dump(UserOut, add_user(db, body)), "User created")


@router.get("/{user_id}")
def get_user(
    user_id: ItemId, me: User = Depends(current_user), db: Session = Depends(get_db)
):
    require_owner(me, user_id)
    return ok(dump(UserOut, get_or_404(db, User, user_id)))


@router.put("/{user_id}")
def update_user(
    user_id: ItemId,
    body: UserUpdate,
    me: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    require_owner(me, user_id)
    user = get_or_404(db, User, user_id)
    user.name, user.email = body.name, body.email.lower()
    db.commit()
    return ok(dump(UserOut, user), "User updated")


@router.delete("/{user_id}")
def delete_user(
    user_id: ItemId, me: User = Depends(admin_user), db: Session = Depends(get_db)
):
    if me.id == user_id:
        raise HTTPException(409, "You cannot delete your own account")
    db.delete(get_or_404(db, User, user_id))
    db.commit()
    return ok(message="User deleted")
