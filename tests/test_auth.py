import pytest

from utils.test_helpers import check, new_user


def test_register_hides_password(anon):
    data = check(anon.request("POST", "/api/auth/register", json=new_user()), 201)
    assert set(data) == {"id", "name", "email", "role"}
    assert data["role"] == "user"


def test_login_and_profile(user, account):
    assert check(user.request("GET", "/api/auth/profile"))["id"] == account["id"]


def test_duplicate_registration(anon, account):
    body = {k: account[k] for k in ("name", "email", "password")}
    check(anon.request("POST", "/api/auth/register", json=body), 409)


@pytest.mark.parametrize("field", ["email", "password"])
def test_invalid_login(anon, account, field):
    creds = {**account, field: "wrong@example.com"}
    response = anon.login(creds["email"], creds["password"])
    check(response, 401)
    assert response.headers["www-authenticate"] == "Bearer"


def test_invalid_token(anon):
    anon.session.headers["Authorization"] = "Bearer not-a-token"
    check(anon.request("GET", "/api/auth/profile"), 401)
