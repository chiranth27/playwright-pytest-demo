"""Tiny task-tracker app used as the system under test."""
import itertools
from flask import Flask, jsonify, redirect, render_template_string, request, session

LOGIN_HTML = """<!doctype html><title>Login</title>
<h1>Sign in</h1>
<form method="post" action="/login">
  <input name="username" data-testid="username" placeholder="Username">
  <input name="password" type="password" data-testid="password" placeholder="Password">
  <button type="submit" data-testid="login-btn">Log in</button>
</form>
{% if error %}<p role="alert" data-testid="login-error">{{ error }}</p>{% endif %}"""

TASKS_HTML = """<!doctype html><title>Tasks</title>
<h1>My Tasks</h1>
<p>Signed in as <span data-testid="user">{{ user }}</span> | <a href="/logout" data-testid="logout">Log out</a></p>
<form id="add-form">
  <input data-testid="task-input" placeholder="New task">
  <button type="submit" data-testid="add-btn">Add</button>
</form>
<p role="alert" data-testid="error"></p>
<ul data-testid="task-list"></ul>
<p data-testid="count"></p>
<script>
const list = document.querySelector('[data-testid=task-list]');
const err = document.querySelector('[data-testid=error]');
async function load() {
  const tasks = await (await fetch('/api/tasks')).json();
  list.innerHTML = '';
  tasks.forEach(t => {
    const li = document.createElement('li');
    li.dataset.testid = 'task';
    li.innerHTML = `<input type="checkbox" data-testid="toggle" ${t.done ? 'checked' : ''}>
      <span data-testid="title">${t.title.replace(/</g, '&lt;')}</span>
      <button data-testid="delete">Delete</button>`;
    li.querySelector('[data-testid=toggle]').onchange = async e => {
      await fetch('/api/tasks/' + t.id, {method: 'PATCH', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({done: e.target.checked})});
      load();
    };
    li.querySelector('[data-testid=delete]').onclick = async () => {
      await fetch('/api/tasks/' + t.id, {method: 'DELETE'}); load();
    };
    list.appendChild(li);
  });
  document.querySelector('[data-testid=count]').textContent = tasks.filter(t => !t.done).length + ' open';
}
document.getElementById('add-form').onsubmit = async e => {
  e.preventDefault();
  const input = document.querySelector('[data-testid=task-input]');
  const title = input.value;
  input.value = '';  // clear immediately so fast typing is not wiped when the response arrives
  const r = await fetch('/api/tasks', {method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({title})});
  if (r.ok) { err.textContent = ''; } else { input.value = title; err.textContent = (await r.json()).error; }
  load();
};
load();
</script>"""

USERS = {"demo": "demo123"}


def create_app(testing=False):
    app = Flask(__name__)
    app.secret_key = "demo-only-secret"
    app.config["TESTING"] = testing
    tasks, ids = {}, itertools.count(1)

    def authed():
        return "user" in session

    @app.get("/")
    def login_page():
        return render_template_string(LOGIN_HTML, error=None)

    @app.post("/login")
    def login():
        u, p = request.form.get("username", ""), request.form.get("password", "")
        if USERS.get(u) == p and p:
            session["user"] = u
            return redirect("/tasks")
        return render_template_string(LOGIN_HTML, error="Invalid username or password"), 401

    @app.get("/logout")
    def logout():
        session.clear()
        return redirect("/")

    @app.get("/tasks")
    def tasks_page():
        if not authed():
            return redirect("/")
        return render_template_string(TASKS_HTML, user=session["user"])

    @app.get("/api/tasks")
    def list_tasks():
        if not authed():
            return jsonify(error="unauthorized"), 401
        return jsonify(list(tasks.values()))

    @app.post("/api/tasks")
    def create_task():
        if not authed():
            return jsonify(error="unauthorized"), 401
        title = ((request.get_json(silent=True) or {}).get("title") or "").strip()
        if not title:
            return jsonify(error="Title is required"), 400
        if len(title) > 100:
            return jsonify(error="Title must be 100 characters or fewer"), 400
        task = {"id": next(ids), "title": title, "done": False}
        tasks[task["id"]] = task
        return jsonify(task), 201

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id):
        if not authed():
            return jsonify(error="unauthorized"), 401
        if task_id not in tasks:
            return jsonify(error="not found"), 404
        tasks[task_id]["done"] = bool((request.get_json(silent=True) or {}).get("done"))
        return jsonify(tasks[task_id])

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        if not authed():
            return jsonify(error="unauthorized"), 401
        if tasks.pop(task_id, None) is None:
            return jsonify(error="not found"), 404
        return "", 204

    if testing:
        @app.post("/api/test/reset")
        def reset():
            tasks.clear()
            return "", 204

    return app
