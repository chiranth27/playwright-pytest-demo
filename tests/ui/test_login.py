import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage
from tests.conftest_data import CREDS


@pytest.mark.smoke
def test_valid_login_lands_on_tasks(page, base_url):
    LoginPage(page, base_url).open().login(**CREDS)
    expect(page).to_have_url(f"{base_url}/tasks")
    expect(page.get_by_test_id("user")).to_have_text("demo")


@pytest.mark.parametrize("username,password", [
    ("demo", "wrong"), ("nobody", "demo123"), ("", ""), ("demo", ""),
])
def test_invalid_login_shows_error(page, base_url, username, password):
    login = LoginPage(page, base_url).open()
    login.login(username, password)
    login.expect_error("Invalid username or password")


def test_tasks_page_requires_login(page, base_url):
    page.goto(f"{base_url}/tasks")
    expect(page).to_have_url(f"{base_url}/")


def test_logout_returns_to_login(logged_in_page, base_url):
    logged_in_page.get_by_test_id("logout").click()
    expect(logged_in_page).to_have_url(f"{base_url}/")
