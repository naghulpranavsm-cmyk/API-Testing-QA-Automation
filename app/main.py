"""Application entry point: startup, logging and error handling."""

import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException

from app.database import Base, engine
from app.logging_config import setup_logging
from app.models import User
from app.routes import auth_routes, order_routes, product_routes, user_routes
from app.schemas import UserCreate

logger = setup_logging()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    email, password = os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")
    if email and password:
        with Session(engine) as db:
            if not db.scalar(select(User).where(User.email == email.lower())):
                admin = UserCreate(name="Admin", email=email, password=password)
                user_routes.add_user(db, admin, role="admin")
    yield


app = FastAPI(title="E-commerce API", version="1.0.0", lifespan=lifespan)
for module in (auth_routes, user_routes, product_routes, order_routes):
    app.include_router(module.router)


def error(
    status: int, message: str, details: list | None = None, headers: dict | None = None
) -> JSONResponse:
    body = {"success": False, "message": message, "errors": details or []}
    return JSONResponse(body, status, headers)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Server error")
        response = error(500, "Internal server error")
    level = logger.info if response.status_code < 400 else logger.warning
    if response.status_code >= 500:
        level = logger.error
    level(
        "%s %s %s %.1fms",
        request.method,
        request.url.path,
        response.status_code,
        (time.perf_counter() - start) * 1000,
    )
    return response


@app.exception_handler(HTTPException)
async def http_error(_request: Request, exc: HTTPException):
    return error(exc.status_code, exc.detail, headers=exc.headers)


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError):
    # Never echo the input back: it may contain a password
    details = [
        {"field": ".".join(map(str, e["loc"])), "message": e["msg"]}
        for e in exc.errors()
    ]
    return error(422, "Validation failed", details)


@app.exception_handler(IntegrityError)
async def conflict(_request: Request, _exc: IntegrityError):
    logger.warning("Database error: constraint violation")
    return error(409, "Conflict: duplicate value or record is in use")


@app.exception_handler(SQLAlchemyError)
async def database_error(_request: Request, exc: SQLAlchemyError):
    logger.error("Database error: %s", type(exc).__name__)
    return error(500, "Database error")
