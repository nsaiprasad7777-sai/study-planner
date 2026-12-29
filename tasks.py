"""The dashboard, and adding, editing, finishing and deleting tasks."""
from datetime import date

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, session, url_for)

import db
from auth import login_required

bp = Blueprint("tasks", __name__)


def read_form():
    """Check what was typed. Returns (title, subject, due) or None."""
    title = request.form.get("title", "").strip()
    subject = request.form.get("subject", "").strip()
    due = request.form.get("due", "")
    try:
        date.fromisoformat(due)
    except ValueError:
        due = ""
    if title and subject and due:
        return title, subject, due
    flash("Fill in the task, subject and due date.")
    return None


def own_task(task_id):
    """Fetch a task only if it belongs to the logged-in person."""
    task = db.get().execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?",
                            (task_id, session["user_id"])).fetchone()
    if task is None:
        abort(404)
    return task


def change(sql, values):
    with db.get() as conn:      # saves automatically
        conn.execute(sql, values)


@bp.route("/")
@login_required
def dashboard():
    rows = db.get().execute(
        "SELECT * FROM tasks WHERE user_id = ? ORDER BY done, due",
        (session["user_id"],)).fetchall()
    today = date.today()
    items = []
    for row in rows:
        days = (date.fromisoformat(row["due"]) - today).days
        if row["done"]:
            status, label = "done", "Done"
        elif days < 0:
            status, label = "late", f"{-days} day(s) overdue"
        elif days <= 3:
            status, label = "soon", "Due today" if days == 0 else f"Due in {days} day(s)"
        else:
            status, label = "later", f"Due in {days} days"
        items.append(dict(row, status=status, label=label))

    # Progress for each subject: {subject: [finished, total]}
    subjects = {}
    for task in items:
        counts = subjects.setdefault(task["subject"], [0, 0])
        counts[0] += task["done"]
        counts[1] += 1

    done = sum(t["done"] for t in items)
    return render_template(
        "dashboard.html", tasks=items, subjects=subjects, done=done,
        percent=round(100 * done / len(items)) if items else 0,
        late=sum(t["status"] == "late" for t in items),
        soon=sum(t["status"] == "soon" for t in items))


@bp.post("/add")
@login_required
def add():
    values = read_form()
    if values:
        change("INSERT INTO tasks (title, subject, due, user_id) VALUES (?,?,?,?)",
               (*values, session["user_id"]))
    return redirect(url_for("tasks.dashboard"))


@bp.route("/edit/<int:task_id>", methods=["GET", "POST"])
@login_required
def edit(task_id):
    task = own_task(task_id)
    if request.method == "POST":
        values = read_form()
        if values:
            change("UPDATE tasks SET title=?, subject=?, due=? WHERE id=?",
                   (*values, task_id))
            return redirect(url_for("tasks.dashboard"))
    return render_template("edit.html", task=task)


@bp.post("/toggle/<int:task_id>")
@login_required
def toggle(task_id):
    own_task(task_id)
    change("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
    return redirect(url_for("tasks.dashboard"))


@bp.post("/delete/<int:task_id>")
@login_required
def delete(task_id):
    own_task(task_id)
    change("DELETE FROM tasks WHERE id = ?", (task_id,))
    return redirect(url_for("tasks.dashboard"))
