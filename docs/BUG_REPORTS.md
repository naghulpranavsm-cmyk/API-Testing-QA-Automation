# Bug Reports
BUG-001 is a real flaw found by code review. BUG-002 to BUG-011 are **hypothetical samples** of failures the tests guard against; they were not observed.

## BUG-001: Concurrent cancellation could restock twice
- **Description:** Both requests could read `pending`.
- **Steps to reproduce:** Send two cancel requests for one pending order at the same moment
- **Expected result:** Stock restored once
- **Actual result:** Possible double restock (identified by review, not reproduced)
- **Severity / Priority:** High / P2
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Fixed with a conditional status update; no concurrency test yet

## BUG-002: [SAMPLE] Duplicate email accepted
- **Description:** Illustrative scenario: duplicate email accepted.
- **Steps to reproduce:** Register the same email twice
- **Expected result:** 409
- **Actual result:** 201, second account
- **Severity / Priority:** High / P1
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-003: [SAMPLE] Login accepts wrong password
- **Description:** Illustrative scenario: login accepts wrong password.
- **Steps to reproduce:** Login with a wrong password
- **Expected result:** 401
- **Actual result:** 200 with token
- **Severity / Priority:** Critical / P1
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-004: [SAMPLE] User can create products
- **Description:** Illustrative scenario: user can create products.
- **Steps to reproduce:** POST /api/products with a user token
- **Expected result:** 403
- **Actual result:** 201
- **Severity / Priority:** Critical / P1
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-005: [SAMPLE] Negative price accepted
- **Description:** Illustrative scenario: negative price accepted.
- **Steps to reproduce:** Create product with price -1
- **Expected result:** 422
- **Actual result:** 201
- **Severity / Priority:** High / P2
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-006: [SAMPLE] Zero quantity accepted
- **Description:** Illustrative scenario: zero quantity accepted.
- **Steps to reproduce:** Order with quantity 0
- **Expected result:** 422
- **Actual result:** 201, empty order
- **Severity / Priority:** Medium / P2
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-007: [SAMPLE] Password hash exposed
- **Description:** Illustrative scenario: password hash exposed.
- **Steps to reproduce:** GET /api/auth/profile
- **Expected result:** No password fields
- **Actual result:** password_hash returned
- **Severity / Priority:** Critical / P1
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-008: [SAMPLE] Huge ID crashes server
- **Description:** Illustrative scenario: huge id crashes server.
- **Steps to reproduce:** GET /api/products/1 followed by 30 zeros
- **Expected result:** 422
- **Actual result:** 500
- **Severity / Priority:** Medium / P2
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-009: [SAMPLE] Unbounded pagination
- **Description:** Illustrative scenario: unbounded pagination.
- **Steps to reproduce:** GET /api/products?limit=1000000
- **Expected result:** 422
- **Actual result:** 200, all rows
- **Severity / Priority:** Medium / P3
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-010: [SAMPLE] User reads another order
- **Description:** Illustrative scenario: user reads another order.
- **Steps to reproduce:** GET another user's order ID
- **Expected result:** 403
- **Actual result:** 200
- **Severity / Priority:** Critical / P1
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)

## BUG-011: [SAMPLE] Failed order reduces stock
- **Description:** Illustrative scenario: failed order reduces stock.
- **Steps to reproduce:** Order more than the stock
- **Expected result:** 409, stock unchanged
- **Actual result:** 409, stock reduced
- **Severity / Priority:** High / P2
- **Environment:** Local, Python 3.12, SQLite
- **Status:** Sample (New)
