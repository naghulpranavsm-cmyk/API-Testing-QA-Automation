# API Documentation
Interactive: `/docs` (Swagger UI), `/openapi.json` (OpenAPI).

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register |
| POST | `/api/auth/login` | Login |
| GET | `/api/auth/profile` | Profile |
| GET | `/api/users` | List Users |
| POST | `/api/users` | Create User |
| GET | `/api/users/{user_id}` | Get User |
| PUT | `/api/users/{user_id}` | Update User |
| DELETE | `/api/users/{user_id}` | Delete User |
| GET | `/api/products` | List Products |
| POST | `/api/products` | Create Product |
| GET | `/api/products/{product_id}` | Get Product |
| PUT | `/api/products/{product_id}` | Update Product |
| DELETE | `/api/products/{product_id}` | Delete Product |
| GET | `/api/orders` | List Orders |
| POST | `/api/orders` | Create Order |
| GET | `/api/orders/{order_id}` | Get Order |
| PUT | `/api/orders/{order_id}` | Update Order |
| DELETE | `/api/orders/{order_id}` | Delete Order |

**Access:** register, login and product reads are public. Product writes, listing, creating and deleting users are admin only. Users can read and update themselves and manage their own orders; only admins ship.

**Envelope:** success `{"success": true, "message": "", "data": {}}`, error `{"success": false, "message": "", "errors": []}`.

**Codes:** 200, 201, 401 (no/bad token), 403 (not allowed), 404, 405, 409 (duplicate, stock, state), 422 (invalid input), 500.
