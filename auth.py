"""Accounts: sign up, log in, log out."""
from functools import wraps
import sqlite3

from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import db

bp = Blueprint("auth", __name__)


def login_required(view):
    """Put above a page so only logged-in people can open it."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def sign_in(user_id, username):
    session.clear()
    session.update(user_id=user_id, username=username)


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["username"].strip()
        password = request.form["password"]
        if not name or len(password) < 8:
            flash("Enter a username and a password of at least 8 characters.")
        else:
            try:
                with db.get() as conn:
                    cur = conn.execute(
                        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                        (name, generate_password_hash(password)))
                sign_in(cur.lastrowid, name)
                return redirect(url_for("tasks.dashboard"))
            except sqlite3.IntegrityError:
                flash("That username is taken. Try another.")
    return render_template("auth.html", new=True)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = db.get().execute("SELECT * FROM users WHERE username = ?",
                                (request.form["username"].strip(),)).fetchone()
        if user and check_password_hash(user["password_hash"],
                                        request.form["password"]):
            sign_in(user["id"], user["username"])
            return redirect(url_for("tasks.dashboard"))
        flash("Wrong username or password.")
    return render_template("auth.html", new=False)


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
