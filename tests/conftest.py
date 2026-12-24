"""Start a real server on a temporary database and build clients."""

import os
import secrets
import socket
import tempfile
import threading
import time

import pytest
import uvicorn

from utils.api_client import APIClient
from utils.test_helpers import check, new_product, new_user

# Must be set before the application is imported
_tmp = tempfile.mkdtemp()
os.environ.update(
    DATABASE_URL=f"sqlite:///{_tmp}/test.db",
    SECRET_KEY=secrets.token_hex(32),
    ADMIN_EMAIL="admin@example.com",
    ADMIN_PASSWORD=secrets.token_urlsafe(16),
)


@pytest.fixture(scope="session")
def base_url():
    from app.main import app

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started:
        assert time.time() < deadline, "Server did not start"
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)


def signed_in(base_url: str, email: str, password: str) -> APIClient:
    data = check(APIClient(base_url).login(email, password))
    return APIClient(base_url, data["access_token"])


@pytest.fixture
def anon(base_url):
    return APIClient(base_url)


@pytest.fixture(scope="session")
def admin(base_url):
    return signed_in(base_url, os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"])


@pytest.fixture
def account(anon):
    payload = new_user()
    data = check(anon.request("POST", "/api/auth/register", json=payload), 201)
    return {**payload, "id": data["id"]}


@pytest.fixture
def user(base_url, account):
    return signed_in(base_url, account["email"], account["password"])


@pytest.fixture
def product(admin):
    data = check(admin.request("POST", "/api/products", json=new_product()), 201)
    yield data
    admin.request("DELETE", f"/api/products/{data['id']}")  # 409 if ordered


@pytest.fixture
def order(user, product):
    body = {"product_id": product["id"], "quantity": 2}
    return check(user.request("POST", "/api/orders", json=body), 201)
