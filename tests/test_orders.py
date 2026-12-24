import pytest

from utils.test_helpers import check


def stock(client, product):
    return check(client.request("GET", f"/api/products/{product['id']}"))["stock"]


def test_create_order(user, product, order):
    assert order["total"] == 2 * product["price"]
    assert order["status"] == "pending"
    assert stock(user, product) == 8
    assert check(user.request("GET", f"/api/orders/{order['id']}")) == order
    assert order in check(user.request("GET", "/api/orders"))


@pytest.mark.parametrize("method", ["PUT", "DELETE"])
def test_cancel_or_delete_restocks(user, product, order, method):
    body = {"status": "cancelled"} if method == "PUT" else None
    check(user.request(method, f"/api/orders/{order['id']}", json=body))
    assert stock(user, product) == 10


def test_shipping_rules(admin, user, order):
    path = f"/api/orders/{order['id']}"
    body = {"status": "shipped"}
    check(user.request("PUT", path, json=body), 403)
    check(admin.request("PUT", path, json=body))
    check(user.request("DELETE", path), 409)


def test_insufficient_stock(user, product):
    body = {"product_id": product["id"], "quantity": 11}
    check(user.request("POST", "/api/orders", json=body), 409)


def test_other_user_cannot_read(admin, order, base_url):
    from utils.api_client import APIClient
    from utils.test_helpers import new_user

    other = new_user()
    check(admin.request("POST", "/api/users", json=other), 201)
    client = APIClient(base_url)
    token = check(client.login(other["email"], other["password"]))["access_token"]
    stranger = APIClient(base_url, token)
    check(stranger.request("GET", f"/api/orders/{order['id']}"), 403)
