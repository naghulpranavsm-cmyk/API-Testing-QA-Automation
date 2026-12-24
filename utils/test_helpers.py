"""Test data builders and response checks."""

import secrets
import uuid


def new_user() -> dict:
    return {
        "name": "Test User",
        "email": f"{uuid.uuid4().hex}@example.com",
        "password": secrets.token_urlsafe(12),
    }


def new_product(**changes) -> dict:
    return {"name": "Keyboard", "price": 499.5, "stock": 10, **changes}


def check(response, status: int = 200):
    """Validate status, headers and envelope; return data."""
    body = response.json()
    assert response.status_code == status, body
    assert response.headers["content-type"].startswith("application/json")
    assert body["success"] is (status < 400)
    assert body["message"]
    return body.get("data")
