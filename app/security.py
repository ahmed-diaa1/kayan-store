"""Password hashing, CSRF, login throttling, role checks and response headers."""

import functools
import re
import secrets
from datetime import datetime, timedelta, timezone

from flask import abort, current_app, flash, g, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .db import query, execute

EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,190}\.[A-Za-z]{2,}$")

# scrypt with a per-password salt; the work factor lives in the stored string so
# it can be raised later without a migration.
HASH_METHOD = "scrypt"


def hash_password(password: str) -> str:
    return generate_password_hash(password, method=HASH_METHOD)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return check_password_hash(password_hash, password)
    except (ValueError, TypeError):
        return False


def password_problem(password: str) -> str | None:
    if len(password) < 10:
        return "Use at least 10 characters."
    if len(password) > 200:
        return "That password is too long."
    if password.lower() in {"password12", "12345678910", "qwertyuiop1"}:
        return "That password is too common."
    return None


def email_problem(email: str) -> str | None:
    if not EMAIL_RE.match(email or ""):
        return "Enter a valid email address."
    return None


# --- CSRF -----------------------------------------------------------------

def csrf_token() -> str:
    token = session.get("csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf"] = token
    return token


def check_csrf() -> None:
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token") or ""
    expected = session.get("csrf") or ""
    if not expected or not secrets.compare_digest(sent, expected):
        abort(400, description="CSRF token missing or invalid.")


# --- session / identity ---------------------------------------------------

def current_user():
    if "user" in g:
        return g.user
    uid = session.get("uid")
    g.user = None
    if uid:
        row = query("SELECT id, email, name, role FROM users WHERE id = ?", (uid,), one=True)
        if row:
            g.user = row
        else:
            session.clear()
    return g.user


def login_user(user_row) -> None:
    # New session id on privilege change, so a pre-login session id is useless.
    session.clear()
    session["uid"] = user_row["id"]
    session["csrf"] = secrets.token_urlsafe(32)
    session.permanent = True


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            flash("Sign in to continue.", "info")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return redirect(url_for("auth.login", next=request.path))
        if user["role"] != "admin":
            abort(403)
        return view(*args, **kwargs)

    return wrapped


# --- login throttling -----------------------------------------------------

WINDOW_MINUTES = 15
MAX_FAILURES = 5


def throttle_remaining(ip: str) -> int:
    since = (datetime.now(timezone.utc) - timedelta(minutes=WINDOW_MINUTES)).strftime(
        "%Y-%m-%dT%H:%M:%S"
    )
    row = query(
        "SELECT COUNT(*) AS n FROM login_attempts WHERE ip = ? AND success = 0 AND ts >= ?",
        (ip, since),
        one=True,
    )
    failures = row["n"] if row else 0
    return max(0, MAX_FAILURES - failures)


def record_attempt(ip: str, email: str, success: bool) -> None:
    execute(
        "INSERT INTO login_attempts (ip, email, success) VALUES (?, ?, ?)",
        (ip, email[:190], 1 if success else 0),
    )


def client_ip() -> str:
    # The app is meant to sit behind a proxy that sets the header; without one
    # the socket address is used and the header is ignored.
    if current_app.config.get("TRUST_PROXY"):
        forwarded = request.headers.get("X-Forwarded-For", "")
        if forwarded:
            return forwarded.split(",")[0].strip()[:64]
    return (request.remote_addr or "unknown")[:64]


# --- headers --------------------------------------------------------------

CSP = (
    "default-src 'self'; "
    "img-src 'self' data:; "
    "style-src 'self'; "
    "script-src 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "object-src 'none'"
)


def apply_security_headers(response):
    response.headers.setdefault("Content-Security-Policy", CSP)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    if current_app.config.get("SESSION_COOKIE_SECURE"):
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
        )
    return response
