# Test Execution Report
Run on 2026-12-25 in a Linux sandbox, Python 3.12.3, everything on one machine.

| Activity | Result |
|---|---|
| Pytest | 63 passed, 0 failed, 97% coverage of `app` |
| Newman (Postman collection) | 24 requests, 83 assertions, 0 failures |
| Locust (10 users, spawn 2/s, 30 s) | 274 requests, 0 failures (0%), 9.1 req/s |
| Bash scripts | Ran on real and missing log files |

| Locust response time | ms |
|---|---|
| Average / median | 233 / 7 |
| Minimum / maximum | 3 / 2476 |
| Login average | 1027 |

Registration and login were much slower than the other calls. The likely cause is bcrypt, which is deliberately CPU-heavy, but this was not profiled.

Reports: [Pytest](samples/test_report.html), [Locust](samples/locust_report.html).
