"""Shared fixtures: app server, browser/page, API client, test-data helpers."""
import os
import threading
from pathlib import Path

import pytest
import requests
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from app.server import create_app
from pages.login_page import LoginPage
from pages.tasks_page import TasksPage

CREDS = {"username": "demo", "password": "demo123"}
ARTIFACTS = Path("artifacts")


@pytest.fixture(scope="session")
def base_url():
    """Start the app on a free port for the whole test session (or use BASE_URL)."""
    if os.getenv("BASE_URL"):
        yield os.environ["BASE_URL"].rstrip("/")
        return
    server = make_server("127.0.0.1", 0, create_app(testing=True))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(autouse=True)
def clean_state(base_url):
    """Every test starts with an empty task list (test isolation)."""
    requests.post(f"{base_url}/api/test/reset", timeout=5).raise_for_status()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        args = ["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []
        # HEADED=1 shows the browser window; SLOWMO=700 slows each action by 700 ms
        opts = {"args": args, "headless": not os.getenv("HEADED"), "slow_mo": int(os.getenv("SLOWMO", "0"))}
        try:
            b = p.chromium.launch(**opts)
        except Exception:  # bundled Chromium not installed -> fall back to system Chrome
            b = p.chromium.launch(channel="chrome", **opts)
        yield b
        b.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    setattr(item, "rep_" + call.when, outcome.get_result())


@pytest.fixture
def page(browser, request):
    context = browser.new_context()
    page = context.new_page()
    yield page
    failed = getattr(request.node, "rep_call", None) and request.node.rep_call.failed
    if failed:  # keep a screenshot of every UI failure for debugging
        ARTIFACTS.mkdir(exist_ok=True)
        page.screenshot(path=str(ARTIFACTS / f"{request.node.name}.png"))
    context.close()


@pytest.fixture
def logged_in_page(page, base_url):
    LoginPage(page, base_url).open().login(**CREDS)
    page.wait_for_url("**/tasks")
    return page


@pytest.fixture
def tasks_page(logged_in_page):
    return TasksPage(logged_in_page)


@pytest.fixture
def api(base_url):
    """Authenticated API client."""
    s = requests.Session()
    s.base_url = base_url
    r = s.post(f"{base_url}/login", data=CREDS, allow_redirects=False, timeout=5)
    assert r.status_code == 302
    return s
