import pytest
import requests


@pytest.mark.api
def test_requires_authentication(base_url):
    assert requests.get(f"{base_url}/api/tasks", timeout=5).status_code == 401


@pytest.mark.api
@pytest.mark.smoke
def test_create_task_returns_201_and_body(api):
    r = api.post(f"{api.base_url}/api/tasks", json={"title": "Buy milk"}, timeout=5)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Buy milk" and body["done"] is False and isinstance(body["id"], int)


@pytest.mark.api
@pytest.mark.parametrize("payload,message", [
    ({"title": ""}, "Title is required"),
    ({"title": "   "}, "Title is required"),
    ({}, "Title is required"),
    ({"title": "x" * 101}, "Title must be 100 characters or fewer"),
])
def test_invalid_title_is_rejected(api, payload, message):
    r = api.post(f"{api.base_url}/api/tasks", json=payload, timeout=5)
    assert r.status_code == 400
    assert r.json()["error"] == message


@pytest.mark.api
def test_title_of_100_chars_is_accepted(api):
    assert api.post(f"{api.base_url}/api/tasks", json={"title": "x" * 100}, timeout=5).status_code == 201


@pytest.mark.api
def test_toggle_then_list_reflects_change(api):
    task = api.post(f"{api.base_url}/api/tasks", json={"title": "Toggle me"}, timeout=5).json()
    r = api.patch(f"{api.base_url}/api/tasks/{task['id']}", json={"done": True}, timeout=5)
    assert r.status_code == 200 and r.json()["done"] is True
    listed = api.get(f"{api.base_url}/api/tasks", timeout=5).json()
    assert [t["done"] for t in listed if t["id"] == task["id"]] == [True]


@pytest.mark.api
def test_delete_is_idempotent_safe(api):
    task = api.post(f"{api.base_url}/api/tasks", json={"title": "Delete me"}, timeout=5).json()
    assert api.delete(f"{api.base_url}/api/tasks/{task['id']}", timeout=5).status_code == 204
    assert api.delete(f"{api.base_url}/api/tasks/{task['id']}", timeout=5).status_code == 404


@pytest.mark.api
def test_update_unknown_task_returns_404(api):
    assert api.patch(f"{api.base_url}/api/tasks/9999", json={"done": True}, timeout=5).status_code == 404
