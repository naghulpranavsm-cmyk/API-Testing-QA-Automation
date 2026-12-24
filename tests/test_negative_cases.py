import pytest

from utils.test_helpers import check, new_product, new_user


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"email": "a@example.com"},
        {**new_user(), "email": "not-an-email"},
        {**new_user(), "name": 123},
        {**new_user(), "role": "admin"},
    ],
    ids=["empty", "missing", "bad-email", "bad-type", "role-injection"],
)
def test_bad_registration(anon, body):
    check(anon.request("POST", "/api/auth/register", json=body), 422)


@pytest.mark.parametrize(
    "body",
    [new_product(price="10"), new_product(stock=1.5), {}],
    ids=["string-price", "float-stock", "empty"],
)
def test_bad_product(admin, body):
    check(admin.request("POST", "/api/products", json=body), 422)


@pytest.mark.parametrize("resource", ["users", "products", "orders"])
@pytest.mark.parametrize("item_id,status", [("abc", 422), (999999, 404)])
def test_invalid_ids(admin, resource, item_id, status):
    check(admin.request("GET", f"/api/{resource}/{item_id}"), status)


@pytest.mark.parametrize("path", ["/api/auth/profile", "/api/users", "/api/orders"])
def test_unauthorized(anon, path):
    check(anon.request("GET", path), 401)


@pytest.mark.parametrize(
    "method,path", [("PATCH", "/api/products"), ("DELETE", "/api/auth/login")]
)
def test_invalid_method(anon, method, path):
    response = anon.request(method, path)
    check(response, 405)
    assert "allow" in response.headers


def test_malformed_json(anon):
    check(
        anon.request(
            "POST",
            "/api/auth/login",
            data="{bad",
            headers={"Content-Type": "application/json"},
        ),
        422,
    )
