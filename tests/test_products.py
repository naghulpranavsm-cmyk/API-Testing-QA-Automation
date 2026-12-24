from utils.test_helpers import check, new_product


def test_read_products(anon, product):
    path = f"/api/products/{product['id']}"
    assert check(anon.request("GET", path)) == product
    assert check(anon.request("GET", "/api/products"))


def test_update_and_delete(admin, product):
    path = f"/api/products/{product['id']}"
    data = check(admin.request("PUT", path, json=new_product(price=10)))
    assert data["price"] == 10
    check(admin.request("DELETE", path))
    check(admin.request("GET", path), 404)


def test_user_cannot_create(user):
    check(user.request("POST", "/api/products", json=new_product()), 403)
