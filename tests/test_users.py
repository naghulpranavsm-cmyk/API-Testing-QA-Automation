from utils.test_helpers import check, new_user


def test_admin_user_lifecycle(admin):
    uid = check(admin.request("POST", "/api/users", json=new_user()), 201)["id"]
    path = f"/api/users/{uid}"
    assert check(admin.request("GET", path))["id"] == uid
    body = {"name": "Renamed", "email": new_user()["email"]}
    assert check(admin.request("PUT", path, json=body))["name"] == "Renamed"
    check(admin.request("DELETE", path))
    check(admin.request("GET", path), 404)


def test_list_users(admin, account):
    assert check(admin.request("GET", "/api/users?limit=100"))


def test_user_cannot_read_others(user, account):
    check(user.request("GET", f"/api/users/{account['id'] + 999}"), 403)
    check(user.request("GET", "/api/users"), 403)


def test_cannot_delete_user_with_orders(admin, order):
    check(admin.request("DELETE", f"/api/users/{order['user_id']}"), 409)
