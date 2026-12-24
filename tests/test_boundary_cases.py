import pytest

from utils.test_helpers import check, new_product, new_user


@pytest.mark.parametrize(
    "changes,status",
    [
        ({"name": ""}, 422),
        ({"name": "   "}, 422),
        ({"name": "x" * 100}, 201),
        ({"name": "x" * 101}, 422),
        ({"price": -1}, 422),
        ({"price": 0}, 422),
        ({"price": 0.01}, 201),
        ({"price": 1e300}, 422),
        ({"stock": 0}, 201),
        ({"stock": -1}, 422),
        ({"stock": 10**30}, 422),
    ],
)
def test_product_limits(admin, changes, status):
    body = new_product(**changes)
    check(admin.request("POST", "/api/products", json=body), status)


@pytest.mark.parametrize("length,status", [(7, 422), (8, 201), (72, 201), (73, 422)])
def test_password_length(anon, length, status):
    body = {**new_user(), "password": "p" * length}
    check(anon.request("POST", "/api/auth/register", json=body), status)


@pytest.mark.parametrize("quantity", [0, -1, 1001, 10**30])
def test_order_quantity(user, product, quantity):
    body = {"product_id": product["id"], "quantity": quantity}
    check(user.request("POST", "/api/orders", json=body), 422)


@pytest.mark.parametrize(
    "query", ["skip=-1", "limit=0", "limit=101", "limit=abc", f"skip={10**30}"]
)
def test_pagination(anon, query):
    check(anon.request("GET", f"/api/products?{query}"), 422)
