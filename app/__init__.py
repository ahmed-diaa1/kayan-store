"""KAYAN store — application factory."""

import os
from datetime import timedelta
from pathlib import Path

import click
from flask import Flask, g, render_template, request, session

from .db import close_db, execute, init_db, query
from .money import money
from .security import (
    apply_security_headers, check_csrf, csrf_token, current_user, password_problem,
)


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    base = Path(__file__).resolve().parent.parent
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-this-key"),
        DATABASE=os.environ.get("DATABASE", str(base / "instance" / "kayan.sqlite3")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
        PERMANENT_SESSION_LIFETIME=timedelta(days=14),
        MAX_CONTENT_LENGTH=64 * 1024,
        TRUST_PROXY=os.environ.get("TRUST_PROXY", "0") == "1",
        CART_COOKIE="kayan_cart",
    )
    if config:
        app.config.update(config)

    database = app.config["DATABASE"]
    if database != ":memory:":
        Path(database).parent.mkdir(parents=True, exist_ok=True)

    app.teardown_appcontext(close_db)

    from . import admin, api, auth, store

    app.register_blueprint(store.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(api.bp)

    app.add_template_filter(money, "money")
    app.add_template_filter(lambda value: f"{int(value):,}", "thousands")

    @app.before_request
    def _api_auth_guard():
        """An unauthenticated API order is a 401, not a CSRF failure."""
        if request.path.startswith("/api/v1/orders") and request.method not in {"GET", "HEAD"}:
            from flask import jsonify

            if not session.get("uid"):
                return jsonify({"error": {"code": "unauthorized", "message": "Sign in before checking out."}}), 401
        return None

    @app.before_request
    def _guard():
        check_csrf()
        current_user()

    @app.after_request
    def _headers(response):
        return apply_security_headers(response)

    @app.context_processor
    def _globals():
        cart_count = 0
        cart = getattr(g, "cart", None)
        if request.endpoint not in {"static", None}:
            from .repo import cart_for, cart_items, cart_totals

            if cart is None:
                token = request.cookies.get(app.config["CART_COOKIE"])
                user = current_user()
                cart = cart_for(token, user["id"] if user else None)
            if cart:
                _, cart_count = cart_totals(cart_items(cart["id"]))
        return {
            "current_user": current_user(),
            "csrf_token": csrf_token(),
            "cart_count": cart_count,
            "store_name": "KAYAN",
        }

    def _wants_json() -> bool:
        return request.path.startswith("/api/") or request.is_json

    @app.errorhandler(400)
    def _bad_request(err):
        message = getattr(err, "description", "Bad request.")
        if _wants_json():
            return {"error": {"code": "bad_request", "message": message}}, 400
        return render_template("errors/400.html", message=message), 400

    @app.errorhandler(403)
    def _forbidden(err):
        if _wants_json():
            return {"error": {"code": "forbidden", "message": "You do not have access to that."}}, 403
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def _not_found(err):
        if _wants_json():
            return {"error": {"code": "not_found", "message": "Not found."}}, 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def _server_error(err):
        if _wants_json():
            return {"error": {"code": "server_error", "message": "Something went wrong."}}, 500
        return render_template("errors/500.html"), 500

    @app.cli.command("create-admin")
    @click.option("--email", prompt="Admin email")
    @click.option("--password", prompt="Password", hide_input=True, confirmation_prompt=True)
    def create_admin_command(email, password):
        """Create or promote an admin account without re-seeding the catalogue."""
        from .security import hash_password

        email = email.strip().lower()
        problem = password_problem(password)
        if problem:
            raise click.ClickException(problem)
        existing = query("SELECT id FROM users WHERE email = ?", (email,), one=True)
        if existing:
            execute(
                "UPDATE users SET password_hash = ?, role = 'admin' WHERE id = ?",
                (hash_password(password), existing["id"]),
            )
            click.echo(f"promoted {email} to admin")
        else:
            execute(
                "INSERT INTO users (email, name, password_hash, role) VALUES (?, ?, ?, 'admin')",
                (email, "Store Admin", hash_password(password)),
            )
            click.echo(f"created admin {email}")

    @app.cli.command("init-db")
    def init_db_command():
        from .db import connect

        conn = connect(app.config["DATABASE"])
        init_db(conn)
        conn.close()
        print(f"schema created at {app.config['DATABASE']}")

    return app
