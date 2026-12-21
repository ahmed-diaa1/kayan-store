import json
import re

import pytest

from app import create_app
from app.db import connect, init_db
from app.security import hash_password

CUSTOMER = {"email": "layla@example.com", "password": "correct-horse-battery", "name": "Layla Hassan"}
ADMIN = {"email": "admin@example.com", "password": "admin-password-123", "name": "Store Admin"}

CATALOGUE = [
    ("halo-headphones", "Halo Headphones", "audio", 24900, 12),
    ("slate-keyboard", "Slate Keyboard", "workspace", 15900, 6),
    ("lumen-lamp", "Lumen Lamp", "lighting", 9900, 3),
    ("terra-mugs", "Terra Mugs", "home", 3900, 40),
]


def _seed(db_path: str) -> None:
    conn = connect(db_path)
    init_db(conn)
    categories = [("audio", "Audio"), ("workspace", "Workspace"), ("lighting", "Lighting"), ("home", "Home")]
    for order, (slug, name) in enumerate(categories, start=1):
        conn.execute("INSERT INTO categories (slug, name, sort_order) VALUES (?, ?, ?)", (slug, name, order))
    cat_ids = {row["slug"]: row["id"] for row in conn.execute("SELECT id, slug FROM categories")}
    for slug, name, category, price, stock in CATALOGUE:
        conn.execute(
            """INSERT INTO products (slug, name, category_id, price_cents, summary, description, specs,
                                     image, stock, featured)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
            (
                slug, name, cat_ids[category], price, f"{name} summary",
                f"{name} description", json.dumps([["Material", "Steel"]]),
                f"/static/img/products/{slug}.svg", stock,
            ),
        )
    for slug, rating, author in (
        ("halo-headphones", 5, "Mostafa Adel"),
        ("halo-headphones", 4, "Hannah Reid"),
        ("terra-mugs", 5, "Aya Khalil"),
    ):
        product_id = conn.execute("SELECT id FROM products WHERE slug = ?", (slug,)).fetchone()[0]
        conn.execute(
            "INSERT INTO reviews (product_id, author, rating, title, body) VALUES (?, ?, ?, ?, ?)",
            (product_id, author, rating, f"{rating} star review", "A realistic sentence about the product."),
        )

    for account, role in ((CUSTOMER, "customer"), (ADMIN, "admin")):
        conn.execute(
            "INSERT INTO users (email, name, password_hash, role) VALUES (?, ?, ?, ?)",
            (account["email"], account["name"], hash_password(account["password"]), role),
        )
    conn.commit()
    conn.close()


@pytest.fixture
def app(tmp_path):
    db_path = tmp_path / "test.sqlite3"
    application = create_app(
        {"TESTING": True, "SECRET_KEY": "test-key", "DATABASE": str(db_path), "SESSION_COOKIE_SECURE": False}
    )
    _seed(str(db_path))
    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    """A connection of its own.

    It deliberately does not borrow the request-scoped connection: holding an
    application context open for the whole test would let one request's `g`
    leak into the next.
    """
    connection = connect(app.config["DATABASE"])
    yield connection
    connection.close()


@pytest.fixture
def csrf(client):
    def token(path="/login"):
        html = client.get(path).get_data(as_text=True)
        match = re.search(r'name="csrf_token" value="([^"]+)"', html)
        assert match, f"no csrf token on {path}"
        return match.group(1)

    return token


@pytest.fixture
def sign_in(client, csrf):
    def run(email, password):
        return client.post(
            "/login", data={"csrf_token": csrf("/login"), "email": email, "password": password}
        )

    return run


@pytest.fixture
def customer_client(client, sign_in):
    sign_in(CUSTOMER["email"], CUSTOMER["password"])
    return client


@pytest.fixture
def admin_client(client, sign_in):
    sign_in(ADMIN["email"], ADMIN["password"])
    return client


@pytest.fixture
def product_ids(db):
    rows = db.execute("SELECT id, slug FROM products ORDER BY id").fetchall()
    return {row["slug"]: row["id"] for row in rows}
