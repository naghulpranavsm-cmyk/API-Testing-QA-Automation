"""Load test. Needs ADMIN_EMAIL and ADMIN_PASSWORD (read from .env)."""

import os
import secrets
import uuid

from dotenv import load_dotenv
from locust import HttpUser, between, task

load_dotenv()


class Shopper(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(0.5, 1.5)

    def login(self, email: str, password: str) -> dict:
        response = self.client.post(
            "/api/auth/login", json={"email": email, "password": password}
        )
        response.raise_for_status()
        token = response.json()["data"]["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def on_start(self) -> None:
        self.admin = self.login(os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"])
        account = {
            "name": "Load",
            "email": f"{uuid.uuid4().hex}@example.com",
            "password": secrets.token_urlsafe(12),
        }
        self.client.post("/api/auth/register", json=account)
        self.user = self.login(account["email"], account["password"])
        product = self.client.post(
            "/api/products",
            headers=self.admin,
            json={"name": "Load item", "price": 10, "stock": 1_000_000},
        )
        self.product_id = product.json()["data"]["id"]
        self.order_id = self.create_order()

    def create_order(self) -> int:
        response = self.client.post(
            "/api/orders",
            headers=self.user,
            json={"product_id": self.product_id, "quantity": 1},
        )
        return response.json()["data"]["id"]

    @task(4)
    def products(self) -> None:
        self.client.get("/api/products")

    @task(1)
    def users(self) -> None:
        self.client.get("/api/users", headers=self.admin)

    @task(2)
    def order(self) -> None:
        self.create_order()

    @task(2)
    def order_details(self) -> None:
        self.client.get(
            f"/api/orders/{self.order_id}", headers=self.user, name="/api/orders/[id]"
        )

    @task(1)
    def sign_in(self) -> None:
        self.login(os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"])
