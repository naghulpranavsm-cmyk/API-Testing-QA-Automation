"""Helpers shared by all routes."""

from typing import Annotated, Any

from fastapi import HTTPException, Path, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.schemas import MAX_ID

ItemId = Annotated[int, Path(ge=1, le=MAX_ID)]
Skip = Annotated[int, Query(ge=0, le=MAX_ID)]
Limit = Annotated[int, Query(ge=1, le=100)]


def ok(data: Any = None, message: str = "Success") -> dict:
    return {"success": True, "message": message, "data": data}


def dump(schema: type[BaseModel], item: Any) -> dict:
    return schema.model_validate(item).model_dump()


def get_or_404(db: Session, model: type, item_id: int) -> Any:
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(404, f"{model.__name__} not found")
    return item


def page(
    db: Session,
    model: type,
    schema: type[BaseModel],
    skip: int,
    limit: int,
    *filters: Any,
) -> dict:
    query = select(model).where(*filters).order_by(model.id)
    items = db.scalars(query.offset(skip).limit(limit))
    return ok([dump(schema, item) for item in items])
