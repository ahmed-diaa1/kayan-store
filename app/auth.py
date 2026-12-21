"""Registration, sign-in and sign-out."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from .db import execute, query
from .repo import audit, merge_cart
from .security import (
    client_ip,
    email_problem,
    hash_password,
    login_user,
    password_problem,
    record_attempt,
    throttle_remaining,
    verify_password,
)

bp = Blueprint("auth", __name__)

SAFE_NEXT = {"/checkout", "/account/orders", "/cart"}


def _next_url():
    target = request.values.get("next", "")
    return target if target in SAFE_NEXT else url_for("store.home")


@bp.route("/register", methods=("GET", "POST"))
def register():
    values = {"name": "", "email": ""}
    errors = {}
    if request.method == "POST":
        values["name"] = (request.form.get("name") or "").strip()
        values["email"] = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm") or ""

        if len(values["name"]) < 2 or len(values["name"]) > 80:
            errors["name"] = "Enter your name."
        problem = email_problem(values["email"])
        if problem:
            errors["email"] = problem
        pw_problem = password_problem(password)
        if pw_problem:
            errors["password"] = pw_problem
        if password != confirm:
            errors["confirm"] = "The two passwords do not match."
        if not errors and query("SELECT 1 FROM users WHERE email = ?", (values["email"],), one=True):
            errors["email"] = "That email already has an account."

        if not errors:
            uid = execute(
                "INSERT INTO users (email, name, password_hash, role) VALUES (?, ?, ?, 'customer')",
                (values["email"], values["name"], hash_password(password)),
            )
            user = query("SELECT id, email, name, role FROM users WHERE id = ?", (uid,), one=True)
            login_user(user)
            merge_cart(request.cookies.get("kayan_cart", ""), user["id"])
            audit(user, "user.register", "user", uid, values["email"])
            flash("Welcome to KAYAN. Your account is ready.", "success")
            return redirect(url_for("store.home"))

    return render_template("auth/register.html", values=values, errors=errors), (
        400 if errors else 200
    )


@bp.route("/login", methods=("GET", "POST"))
def login():
    values = {"email": ""}
    error = None
    if request.method == "POST":
        values["email"] = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        ip = client_ip()

        if throttle_remaining(ip) <= 0:
            error = "Too many attempts. Try again in a few minutes."
            return render_template("auth/login.html", values=values, error=error), 429

        user = query("SELECT * FROM users WHERE email = ?", (values["email"],), one=True)
        if user and verify_password(user["password_hash"], password):
            record_attempt(ip, values["email"], True)
            execute("UPDATE users SET last_login_at = strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE id = ?", (user["id"],))
            login_user(user)
            merge_cart(request.cookies.get("kayan_cart", ""), user["id"])
            audit(user, "user.login", "user", user["id"], ip)
            flash("Signed in.", "success")
            return redirect(_next_url())

        record_attempt(ip, values["email"], False)
        error = "Email or password is incorrect."
        return render_template("auth/login.html", values=values, error=error), 401

    return render_template("auth/login.html", values=values, error=None)


@bp.post("/logout")
def logout():
    session.clear()
    flash("Signed out.", "info")
    return redirect(url_for("store.home"))
