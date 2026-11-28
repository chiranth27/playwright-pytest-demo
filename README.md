# Task Tracker - Playwright + pytest test automation demo

A tiny Flask task-tracker (login, add/complete/delete tasks, REST API) with an automated test suite.

## What's covered
- **UI tests (Playwright, Python)** - login, validation, add/complete/delete, XSS escaping
- **API tests (pytest + requests)** - auth, status codes, validation boundaries, 404s
- **Hybrid test** - data seeded via API, asserted in the browser
- **Design** - Page Object Model (`pages/`), reusable fixtures (`conftest.py`), parametrized tests,
  per-test isolation (state reset), failure screenshots (`artifacts/`), markers (`smoke`, `api`)
- **CI** - `.gitlab-ci.yml` runs the suite and publishes the JUnit report and screenshots

## Run
    pip install -r requirements.txt
    playwright install chromium
    pytest                 # everything
    pytest -m smoke        # quick checks
    pytest -m api          # no browser needed
    BASE_URL=https://staging.example.com pytest   # point at another environment
