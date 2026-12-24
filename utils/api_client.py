"""Reusable HTTP client."""

import requests


class APIClient:
    def __init__(self, base_url: str, token: str | None = None) -> None:
        self.base_url = base_url
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        return self.session.request(method, self.base_url + path, timeout=10, **kwargs)

    def login(self, email: str, password: str) -> requests.Response:
        return self.request(
            "POST", "/api/auth/login", json={"email": email, "password": password}
        )
