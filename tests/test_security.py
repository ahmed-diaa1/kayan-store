from app.db import get_db


def test_security_headers(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]


def test_post_without_csrf_is_rejected(client, product_ids):
    response = client.post("/cart/add", data={"product_id": product_ids["halo-headphones"], "quantity": 1})
    assert response.status_code == 400


def test_csrf_with_wrong_token_is_rejected(client, product_ids):
    response = client.post(
        "/cart/add",
        data={"csrf_token": "not-the-token", "product_id": product_ids["halo-headphones"], "quantity": 1},
    )
    assert response.status_code == 400


def test_password_is_stored_as_a_scrypt_hash(client, csrf, db):
    client.post(
        "/register",
        data={
            "csrf_token": csrf("/register"),
            "name": "Hash Check",
            "email": "hash@example.com",
            "password": "a-very-long-password",
            "confirm": "a-very-long-password",
        },
    )
    row = db.execute("SELECT password_hash FROM users WHERE email = ?", ("hash@example.com",)).fetchone()
    assert row["password_hash"] != "a-very-long-password"
    assert row["password_hash"].startswith("scrypt:")


def test_search_cannot_inject_sql(client, db):
    payload = "%' OR 1=1; DROP TABLE products; --"
    response = client.get("/products", query_string={"q": payload})
    assert response.status_code == 200
    assert db.execute("SELECT COUNT(*) AS n FROM products").fetchone()["n"] == 4


def test_product_names_are_escaped(admin_client, client, csrf):
    admin_client.post(
        "/admin/products/new",
        data={
            "csrf_token": csrf("/admin/products/new"),
            "name": "<script>alert(1)</script>",
            "slug": "xss-probe",
            "category_id": 1,
            "price": "10.00",
            "stock": "5",
            "summary": "probe",
            "description": "probe",
        },
    )
    page = client.get("/product/xss-probe").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_sign_in_is_throttled(client, csrf):
    for _ in range(5):
        client.post(
            "/login",
            data={"csrf_token": csrf("/login"), "email": "layla@example.com", "password": "wrong-password"},
        )
    response = client.post(
        "/login",
        data={"csrf_token": csrf("/login"), "email": "layla@example.com", "password": "correct-horse-battery"},
    )
    assert response.status_code == 429


def test_customer_cannot_open_admin(client, customer_client):
    assert customer_client.get("/admin/").status_code == 403
    assert customer_client.get("/admin/orders").status_code == 403


def test_anonymous_is_sent_to_sign_in(client):
    response = client.get("/admin/")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_card_number_is_never_stored(customer_client, csrf, db):
    product_id = db.execute("SELECT id FROM products LIMIT 1").fetchone()["id"]
    customer_client.post(
        "/cart/add",
        data={"csrf_token": csrf("/login"), "product_id": product_id, "quantity": 1},
    )
    customer_client.post(
        "/checkout",
        data={
            "csrf_token": csrf("/checkout"),
            "name": "Layla Hassan",
            "line1": "14 Sharia 26 July",
            "city": "Cairo",
            "postal": "11511",
            "country": "Egypt",
            "email": "layla@example.com",
            "card_number": "4242 4242 4242 4242",
            "exp_month": "12",
            "exp_year": "29",
            "cvc": "123",
        },
    )
    dump = "\n".join(db.iterdump())
    assert "4242424242424242" not in dump
    assert db.execute("SELECT card_last4 FROM orders").fetchone()["card_last4"] == "4242"


def test_api_requires_csrf_header(client, product_ids):
    response = client.post("/api/v1/cart", json={"product_id": product_ids["halo-headphones"], "quantity": 1})
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "bad_request"
