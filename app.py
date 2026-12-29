"""Start here. Creates the web app and connects its parts."""
import secrets
import threading
import webbrowser
from pathlib import Path

from flask import Flask, abort, request, session

import auth
import db
import tasks

FOLDER = Path(__file__).parent


def secret_key():
    """A private key that keeps logins safe. Made once, then reused."""
    path = FOLDER / "secret.key"
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text()


def create_app(database=FOLDER / "planner.db"):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=secret_key(), DATABASE=str(database),
                      SESSION_COOKIE_SAMESITE="Lax")
    db.init(app)
    app.register_blueprint(auth.bp)    # sign up, log in, log out
    app.register_blueprint(tasks.bp)   # dashboard and tasks

    @app.before_request
    def check_form_token():
        # Blocks other websites from submitting forms as you (CSRF).
        if request.method == "POST":
            sent = request.form.get("token")
            if not sent or sent != session.get("token"):
                abort(400, "This page expired. Go back, refresh and try again.")

    @app.context_processor
    def form_token():
        # Makes {{ token }} available in every page.
        if "token" not in session:
            session["token"] = secrets.token_hex(16)
        return {"token": session["token"]}

    return app


if __name__ == "__main__":
    address = "http://127.0.0.1:5000"
    threading.Timer(1, webbrowser.open, [address]).start()  # open the browser
    create_app().run(port=5000)
