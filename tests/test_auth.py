from app.db import get_db


def test_register_creates_customer(client, csrf):
    response = client.post(
        "/register",
        data={
            "csrf_token": csrf("/register"),
            "name": "Omar Adel",
            "email": "omar@example.com",
            "password": "a-long-password",
            "confirm": "a-long-password",
        },
    )
    assert response.status_code == 302
    with client.application.app_context():
        row = get_db().execute("SELECT role, email FROM users WHERE email = ?", ("omar@example.com",)).fetchone()
    assert row["role"] == "customer"


def test_duplicate_email_is_refused(client, csrf):
    response = client.post(
        "/register",
        data={
            "csrf_token": csrf("/register"),
            "name": "Copy Cat",
            "email": "layla@example.com",
            "password": "a-long-password",
            "confirm": "a-long-password",
        },
    )
    assert response.status_code == 400
    assert b"already has an account" in response.data


def test_short_password_is_refused(client, csrf):
    response = client.post(
        "/register",
        data={
            "csrf_token": csrf("/register"),
            "name": "Short Pass",
            "email": "short@example.com",
            "password": "abc",
            "confirm": "abc",
        },
    )
    assert response.status_code == 400
    assert b"at least 10 characters" in response.data


def test_sign_in_and_out(client, sign_in, csrf):
    assert sign_in("layla@example.com", "correct-horse-battery").status_code == 302
    assert b"Layla" in client.get("/account/orders").data

    client.post("/logout", data={"csrf_token": csrf("/login")})
    response = client.get("/account/orders")
    assert response.status_code == 302


def test_wrong_password_is_rejected(client, sign_in):
    response = sign_in("layla@example.com", "not-the-password")
    assert response.status_code == 401
    assert b"incorrect" in response.data


def test_session_cookie_changes_on_sign_in(client, csrf, sign_in):
    client.get("/login")
    before = client.get_cookie("session").value
    sign_in("layla@example.com", "correct-horse-battery")
    after = client.get_cookie("session").value
    assert before != after
