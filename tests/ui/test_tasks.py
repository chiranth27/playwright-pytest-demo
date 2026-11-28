import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
def test_add_task_appears_in_list(tasks_page):
    tasks_page.add("Write Playwright tests")
    expect(tasks_page.item("Write Playwright tests")).to_be_visible()
    tasks_page.expect_open_count(1)


def test_empty_title_shows_validation_error(tasks_page):
    tasks_page.add("   ")
    expect(tasks_page.error).to_have_text("Title is required")
    expect(tasks_page.items).to_have_count(0)


def test_completing_task_updates_open_count(tasks_page):
    tasks_page.add("Task A")
    expect(tasks_page.item("Task A")).to_be_visible()
    tasks_page.add("Task B")
    expect(tasks_page.item("Task B")).to_be_visible()
    tasks_page.expect_open_count(2)
    tasks_page.toggle("Task A")
    tasks_page.expect_open_count(1)
    expect(tasks_page.item("Task A").get_by_test_id("toggle")).to_be_checked()


def test_delete_task_removes_it(tasks_page):
    tasks_page.add("Temporary")
    tasks_page.delete("Temporary")
    expect(tasks_page.items).to_have_count(0)


def test_html_in_title_is_escaped(tasks_page):
    tasks_page.add("<b>bold</b>")
    expect(tasks_page.item("<b>bold</b>").get_by_test_id("title")).to_have_text("<b>bold</b>")


def test_task_created_via_api_shows_in_ui(tasks_page, logged_in_page, base_url):
    """Hybrid test: seed data through the API (shares the browser's session), assert in the UI."""
    resp = logged_in_page.request.post(f"{base_url}/api/tasks", data={"title": "Seeded via API"})
    assert resp.status == 201
    logged_in_page.reload()
    expect(tasks_page.item("Seeded via API")).to_be_visible()
