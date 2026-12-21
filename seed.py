"""Create the schema and load the store.

    python seed.py            # schema, catalogue and the admin account
    python seed.py --demo     # the same, plus the demo reviews, customers,
                              # order history and contact messages

The demo rows are opt-in. This script runs from the container entrypoint on
every start, so the default path has to be safe to repeat: it creates what is
missing and never deletes a review, a message, or a stock level that came from
a real customer.
"""

import argparse
import json
import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.catalogue import CATEGORIES, CUSTOMERS, MESSAGES, ORDERS, PRODUCTS, REVIEWS
from app.db import connect, init_db
from app.money import shipping_for
from app.security import hash_password


def _stamp(days_ago: float, hour: int = 14) -> str:
    when = datetime.now(timezone.utc) - timedelta(days=days_ago)
    when = when.replace(hour=hour, minute=(int(days_ago * 7) % 60), second=0, microsecond=0)
    return when.strftime("%Y-%m-%dT%H:%M:%SZ")


def _seed_catalogue(conn, refresh: bool) -> dict:
    """Insert categories and products, and return {slug: id}.

    `refresh` is the demo path: it rewrites stock, sold counts and copy from
    catalogue.py so a demo store always matches the source. The default path
    only fills in products that do not exist yet, because on a real store the
    catalogue is edited in the admin, not here.
    """
    for slug, name, order in CATEGORIES:
        conn.execute(
            "INSERT OR IGNORE INTO categories (slug, name, sort_order) VALUES (?, ?, ?)",
            (slug, name, order),
        )
    cat_ids = {row["slug"]: row["id"] for row in conn.execute("SELECT id, slug FROM categories")}

    conflict = (
        """ON CONFLICT (slug) DO UPDATE SET
               name = excluded.name,
               category_id = excluded.category_id,
               price_cents = excluded.price_cents,
               summary = excluded.summary,
               description = excluded.description,
               specs = excluded.specs,
               image = excluded.image,
               stock = excluded.stock,
               sold = excluded.sold,
               featured = excluded.featured"""
        if refresh
        else "ON CONFLICT (slug) DO NOTHING"
    )
    for item in PRODUCTS:
        conn.execute(
            f"""INSERT INTO products (slug, name, category_id, price_cents, summary, description,
                                      specs, image, stock, sold, featured)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                {conflict}""",
            (
                item["slug"], item["name"], cat_ids[item["category"]], item["price"],
                item["summary"], item["description"], json.dumps(item["specs"]),
                f"/static/img/products/{item['slug']}.jpg", item["stock"], item["sold"],
                item["featured"],
            ),
        )
    return {row["slug"]: row["id"] for row in conn.execute("SELECT id, slug FROM products")}


def _seed_demo(conn, product_ids: dict) -> None:
    """The demo store: reviews, a contact inbox, past customers and orders."""
    # Reviews are regenerated so their dates stay recent.
    conn.execute("DELETE FROM reviews")
    for slug, entries in REVIEWS.items():
        for author, rating, days_ago, title, body in entries:
            conn.execute(
                """INSERT INTO reviews (product_id, author, rating, title, body, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (product_ids[slug], author, rating, title, body, _stamp(days_ago)),
            )

    conn.execute("DELETE FROM contact_messages")
    for name, email, days_ago, subject, message in MESSAGES:
        conn.execute(
            """INSERT INTO contact_messages (name, email, subject, message, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (name, email, subject, message, _stamp(days_ago, hour=11)),
        )

    # Customers who have ordered before. Their passwords are random and thrown
    # away: these are demo accounts, not logins.
    customer_ids = {}
    for name, email, joined_days_ago in CUSTOMERS:
        row = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if row:
            customer_ids[email] = row["id"]
            continue
        cursor = conn.execute(
            """INSERT INTO users (email, name, password_hash, role, created_at)
               VALUES (?, ?, ?, 'customer', ?)""",
            (email, name, hash_password(secrets.token_urlsafe(32)), _stamp(joined_days_ago)),
        )
        customer_ids[email] = cursor.lastrowid

    if conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 0:
        year = datetime.now().year
        for index, (email, days_ago, status, city, country, lines) in enumerate(ORDERS, start=1):
            items = [(product_ids[slug], quantity) for slug, quantity in lines]
            subtotal = 0
            for pid, qty in items:
                price = conn.execute("SELECT price_cents FROM products WHERE id = ?", (pid,)).fetchone()[0]
                subtotal += price * qty
            shipping = shipping_for(subtotal)
            name = conn.execute("SELECT name FROM users WHERE id = ?", (customer_ids[email],)).fetchone()[0]
            cursor = conn.execute(
                """INSERT INTO orders (number, user_id, email, status, subtotal_cents, shipping_cents,
                                       total_cents, ship_name, ship_line1, ship_city, ship_postal,
                                       ship_country, card_brand, card_last4, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    f"KY-{year}-{index:05d}", customer_ids[email], email, status, subtotal, shipping,
                    subtotal + shipping, name, "18 Sharia 9, Maadi", city, "11511", country,
                    "Visa", "4242", _stamp(days_ago, hour=9 + index % 9),
                ),
            )
            order_id = cursor.lastrowid
            for pid, qty in items:
                product = conn.execute(
                    "SELECT name, slug, price_cents FROM products WHERE id = ?", (pid,)
                ).fetchone()
                conn.execute(
                    """INSERT INTO order_items (order_id, product_id, name, slug, unit_price_cents, quantity)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (order_id, pid, product["name"], product["slug"], product["price_cents"], qty),
                )
            conn.execute(
                """INSERT INTO payments (order_id, reference, status, amount_cents, brand, last4, created_at)
                   VALUES (?, ?, 'succeeded', ?, 'Visa', '4242', ?)""",
                (order_id, "sbx_" + secrets.token_hex(9), subtotal + shipping, _stamp(days_ago, hour=9 + index % 9)),
            )
        print(f"seeded {len(ORDERS)} historical orders")


def _seed_admin(conn) -> None:
    email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
    password = os.environ.get("ADMIN_PASSWORD", "")
    if email and password:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            conn.execute(
                "UPDATE users SET password_hash = ?, role = 'admin' WHERE id = ?",
                (hash_password(password), existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO users (email, name, password_hash, role) VALUES (?, ?, ?, 'admin')",
                (email, "Store Admin", hash_password(password)),
            )
        conn.commit()
        print(f"admin ready: {email}")
    else:
        print("ADMIN_EMAIL / ADMIN_PASSWORD not set, so no admin was created.")
        print("Set both and run this again, or run: flask --app app create-admin")


def seed(db_path: str, demo: bool = False) -> None:
    conn = connect(db_path)
    init_db(conn)

    product_ids = _seed_catalogue(conn, refresh=demo)
    if demo:
        _seed_demo(conn, product_ids)
    conn.commit()
    _seed_admin(conn)

    counts = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    reviews = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0]
    orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    conn.close()
    where = "with demo content" if demo else "schema, catalogue and admin only"
    print(f"seeded {counts} products, {reviews} reviews, {orders} orders at {db_path} ({where})")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Create the KAYAN schema and load the catalogue.")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="also load the demo reviews, customers, order history and contact messages",
    )
    parser.add_argument(
        "--database",
        default=None,
        help="SQLite file to write (default: $DATABASE or instance/kayan.sqlite3)",
    )
    args = parser.parse_args(argv)

    demo = args.demo or os.environ.get("SEED_DEMO", "") == "1"
    target = (
        args.database
        or os.environ.get("DATABASE")
        or str(Path(__file__).parent / "instance" / "kayan.sqlite3")
    )
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    seed(target, demo=demo)


if __name__ == "__main__":
    main()
