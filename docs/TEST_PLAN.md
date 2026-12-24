# QA Test Plan
**Scope:** all 18 REST endpoints: functional, negative, boundary, authorization and basic load.
**Out of scope:** UI, penetration testing, high-concurrency race testing.
**Approach:** Pytest + Requests (automated), Postman (manual and Newman), Locust (load).
**Environment:** Python 3.12, SQLite, temporary database per automated run.
**Entry:** dependencies installed, `.env` set. **Exit:** all tests pass, no open Critical/High defects.
**Risks:** SQLite limits concurrent writes; local load figures do not represent production.
