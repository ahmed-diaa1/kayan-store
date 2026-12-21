"""Queries for the catalogue, carts and orders.

Filters are appended as parameters, never interpolated, and the sort key is
chosen from a fixed allow-list so an arbitrary ORDER BY cannot reach SQLite.
"""

import json
import secrets
from datetime import datetime

from .db import execute, get_db, query

SORTS = {
    "curated": "p.id ASC",
    "newest": "p.created_at DESC, p.id DESC",
    "price-asc": "p.price_cents ASC, p.name ASC",
    "price-desc": "p.price_cents DESC, p.name ASC",
    "name": "p.name ASC",
}

# The only order states the schema allows; a filter value outside this set is
# ignored rather than passed to SQL.
ORDER_STATUSES = ("paid", "shipped", "cancelled")


# --- catalogue ------------------------------------------------------------

def categories():
    return query("SELECT * FROM categories ORDER BY sort_order, name")


def price_bounds():
    row = query("SELECT MIN(price_cents) AS lo, MAX(price_cents) AS hi FROM products", one=True)
    return (row["lo"] or 0, row["hi"] or 0)


def list_products(q="", cats=(), lo=None, hi=None, sort="newest", page=1, per_page=9, featured=None):
    where = ["1 = 1"]
    params = []
    if q:
        where.append("(p.name LIKE ? OR p.summary LIKE ? OR p.description LIKE ?)")
        like = f"%{q}%"
        params += [like, like, like]
    if cats:
        marks = ",".join("?" for _ in cats)
        where.append(f"c.slug IN ({marks})")
        params += list(cats)
    if lo is not None:
        where.append("p.price_cents >= ?")
        params.append(lo)
    if hi is not None:
        where.append("p.price_cents <= ?")
        params.append(hi)
    if featured is not None:
        where.append("p.featured = ?")
        params.append(1 if featured else 0)

    clause = " AND ".join(where)
    order = SORTS.get(sort, SORTS["newest"])

    total = query(
        f"""SELECT COUNT(*) AS n FROM products p
            JOIN categories c ON c.id = p.category_id WHERE {clause}""",
        params,
        one=True,
    )["n"]

    offset = max(0, (page - 1) * per_page)
    rows = query(
        f"""SELECT p.*, c.name AS category_name, c.slug AS category_slug
            FROM products p JOIN categories c ON c.id = p.category_id
            WHERE {clause} ORDER BY {order} LIMIT ? OFFSET ?""",
        params + [per_page, offset],
    )
    return rows, total


def product_by_slug(slug):
    return query(
        """SELECT p.*, c.name AS category_name, c.slug AS category_slug
           FROM products p JOIN categories c ON c.id = p.category_id
           WHERE p.slug = ?""",
        (slug,),
        one=True,
    )


def product_by_id(pid):
    return query("SELECT * FROM products WHERE id = ?", (pid,), one=True)


def specs_of(product):
    try:
        return json.loads(product["specs"] or "[]")
    except (json.JSONDecodeError, TypeError):
        return []


def related_products(product, limit=3):
    return query(
        """SELECT p.*, c.name AS category_name, c.slug AS category_slug
           FROM products p JOIN categories c ON c.id = p.category_id
           WHERE p.category_id = ? AND p.id != ?
           ORDER BY p.featured DESC, p.price_cents ASC LIMIT ?""",
        (product["category_id"], product["id"], limit),
    )


# --- cart -----------------------------------------------------------------

def cart_for(token, user_id=None, create=False):
    row = None
    if token:
        row = query("SELECT * FROM carts WHERE token = ?", (token,), one=True)
    if row is None and user_id:
        row = query("SELECT * FROM carts WHERE user_id = ? ORDER BY id DESC", (user_id,), one=True)
    if row is None and create:
        token = token or secrets.token_urlsafe(24)
        cid = execute("INSERT INTO carts (token, user_id) VALUES (?, ?)", (token, user_id))
        row = query("SELECT * FROM carts WHERE id = ?", (cid,), one=True)
    return row


def cart_items(cart_id):
    return query(
        """SELECT ci.id AS item_id, ci.quantity, p.*, c.name AS category_name
           FROM cart_items ci
           JOIN products p ON p.id = ci.product_id
           JOIN categories c ON c.id = p.category_id
           WHERE ci.cart_id = ? ORDER BY ci.id""",
        (cart_id,),
    )


def cart_totals(items):
    subtotal = sum(i["price_cents"] * i["quantity"] for i in items)
    count = sum(i["quantity"] for i in items)
    return subtotal, count


def add_to_cart(cart_id, product_id, quantity):
    conn = get_db()
    existing = query(
        "SELECT quantity FROM cart_items WHERE cart_id = ? AND product_id = ?",
        (cart_id, product_id),
        one=True,
    )
    if existing:
        qty = min(20, existing["quantity"] + quantity)
        conn.execute("UPDATE cart_items SET quantity = ? WHERE cart_id = ? AND product_id = ?",
                     (qty, cart_id, product_id))
    else:
        conn.execute("INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (?, ?, ?)",
                     (cart_id, product_id, min(20, quantity)))
    conn.commit()


def set_cart_quantity(cart_id, product_id, quantity):
    conn = get_db()
    if quantity <= 0:
        conn.execute("DELETE FROM cart_items WHERE cart_id = ? AND product_id = ?",
                     (cart_id, product_id))
    else:
        conn.execute("UPDATE cart_items SET quantity = ? WHERE cart_id = ? AND product_id = ?",
                     (min(20, quantity), cart_id, product_id))
    conn.commit()


def merge_cart(token, user_id):
    """Attach a guest cart to the account, folding in any cart it already had."""
    guest = query("SELECT * FROM carts WHERE token = ?", (token,), one=True) if token else None
    if guest is None or guest["user_id"] == user_id:
        return
    owned = query("SELECT * FROM carts WHERE user_id = ? AND id != ?", (user_id, guest["id"]), one=True)
    conn = get_db()
    if owned:
        for item in cart_items(guest["id"]):
            conn.execute(
                """INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (?, ?, ?)
                   ON CONFLICT (cart_id, product_id) DO UPDATE
                   SET quantity = MIN(20, cart_items.quantity + excluded.quantity)""",
                (owned["id"], item["id"], item["quantity"]),
            )
        conn.execute("DELETE FROM carts WHERE id = ?", (guest["id"],))
    else:
        conn.execute("UPDATE carts SET user_id = ? WHERE id = ?", (user_id, guest["id"]))
    conn.commit()


def clear_cart(cart_id):
    execute("DELETE FROM cart_items WHERE cart_id = ?", (cart_id,))


# --- orders ---------------------------------------------------------------

def _next_order_number(conn):
    year = datetime.now().year
    row = conn.execute("SELECT COUNT(*) AS n FROM orders").fetchone()
    return f"KY-{year}-{row['n'] + 1:05d}"


def create_order(*, user_id, cart_id, email, items, ship, card, subtotal, shipping):
    """Insert the order, its lines and the payment in one transaction.

    Stock is decremented with a guard in the same transaction, so two shoppers
    cannot buy the last unit of the same product.
    """
    conn = get_db()
    with conn:  # BEGIN / COMMIT, rollback on exception
        number = _next_order_number(conn)
        cur = conn.execute(
            """INSERT INTO orders (number, user_id, email, status, subtotal_cents, shipping_cents,
                                   total_cents, ship_name, ship_line1, ship_city, ship_postal,
                                   ship_country, card_brand, card_last4)
               VALUES (?, ?, ?, 'paid', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                number, user_id, email, subtotal, shipping, subtotal + shipping,
                ship["name"], ship["line1"], ship["city"], ship["postal"], ship["country"],
                card["brand"], card["last4"],
            ),
        )
        order_id = cur.lastrowid
        for item in items:
            updated = conn.execute(
                "UPDATE products SET stock = stock - ?, sold = sold + ? WHERE id = ? AND stock >= ?",
                (item["quantity"], item["quantity"], item["id"], item["quantity"]),
            )
            if updated.rowcount != 1:
                raise ValueError(f"{item['name']} just sold out")
            conn.execute(
                """INSERT INTO order_items (order_id, product_id, name, slug, unit_price_cents, quantity)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (order_id, item["id"], item["name"], item["slug"], item["price_cents"], item["quantity"]),
            )
        conn.execute(
            """INSERT INTO payments (order_id, reference, status, amount_cents, brand, last4)
               VALUES (?, ?, 'succeeded', ?, ?, ?)""",
            (order_id, card["reference"], subtotal + shipping, card["brand"], card["last4"]),
        )
        conn.execute("DELETE FROM cart_items WHERE cart_id = ?", (cart_id,))
    return number


def order_by_number(number):
    return query("SELECT * FROM orders WHERE number = ?", (number,), one=True)


def order_items(order_id):
    return query("SELECT * FROM order_items WHERE order_id = ? ORDER BY id", (order_id,))


def orders_for_user(user_id):
    return query("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (user_id,))


def recent_orders(limit=8):
    return query("SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,))


def admin_orders(status="", page=1, per_page=25):
    """One page of orders for the back office, newest first.

    Returns the rows for the page that was actually served, the number of
    matching orders and the page count, so the template can draw a pager
    without a second round trip and an out-of-range page lands on the last one.
    """
    where = ""
    params = []
    if status in ORDER_STATUSES:
        where = "WHERE status = ?"
        params.append(status)

    total = query(f"SELECT COUNT(*) AS n FROM orders {where}", params, one=True)["n"]
    pages = max(1, (total + per_page - 1) // per_page)
    page = min(max(1, page), pages)
    rows = query(
        f"SELECT * FROM orders {where} ORDER BY id DESC LIMIT ? OFFSET ?",
        params + [per_page, (page - 1) * per_page],
    )
    return rows, total, page, pages


def admin_stats():
    return {
        "revenue": query("SELECT COALESCE(SUM(total_cents), 0) AS v FROM orders WHERE status != 'cancelled'", one=True)["v"],
        "orders": query("SELECT COUNT(*) AS v FROM orders", one=True)["v"],
        "customers": query("SELECT COUNT(*) AS v FROM users WHERE role = 'customer'", one=True)["v"],
        "products": query("SELECT COUNT(*) AS v FROM products", one=True)["v"],
        "low_stock": query("SELECT COUNT(*) AS v FROM products WHERE stock <= 5", one=True)["v"],
    }


def low_stock_products(limit=6):
    return query("SELECT * FROM products WHERE stock <= 5 ORDER BY stock ASC, name LIMIT ?", (limit,))


def audit(actor, action, entity="", entity_id="", detail=""):
    execute(
        "INSERT INTO audit_log (actor_id, actor, action, entity, entity_id, detail) VALUES (?, ?, ?, ?, ?, ?)",
        ((actor["id"] if actor else None), (actor["email"] if actor else "system"),
         action, entity, str(entity_id), detail[:500]),
    )


def recent_audit(limit=12):
    return query("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,))


# --- reviews --------------------------------------------------------------

def ratings_map(product_ids):
    """Average rating and count for a page of products, in one query."""
    ids = list({p for p in product_ids if p})
    if not ids:
        return {}
    marks = ",".join("?" for _ in ids)
    rows = query(
        f"""SELECT product_id, AVG(rating) AS average, COUNT(*) AS n
            FROM reviews WHERE product_id IN ({marks}) GROUP BY product_id""",
        tuple(ids),
    )
    return {row["product_id"]: (row["average"], row["n"]) for row in rows}


def rating_summary(product_id):
    rows = query(
        "SELECT rating, COUNT(*) AS n FROM reviews WHERE product_id = ? GROUP BY rating",
        (product_id,),
    )
    counts = {star: 0 for star in range(1, 6)}
    for row in rows:
        counts[row["rating"]] = row["n"]
    total = sum(counts.values())
    average = sum(star * n for star, n in counts.items()) / total if total else 0
    return {"average": average, "count": total, "counts": counts}


def reviews_for(product_id, limit=10):
    return query(
        """SELECT author, rating, title, body, created_at FROM reviews
           WHERE product_id = ? ORDER BY created_at DESC, id DESC LIMIT ?""",
        (product_id, limit),
    )


def add_review(product_id, user_id, author, rating, title, body):
    return execute(
        """INSERT INTO reviews (product_id, user_id, author, rating, title, body)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (product_id, user_id, author, rating, title, body),
    )


def recent_reviews(limit=5):
    return query(
        """SELECT r.*, p.name AS product_name, p.slug FROM reviews r
           JOIN products p ON p.id = r.product_id
           ORDER BY r.id DESC LIMIT ?""",
        (limit,),
    )


# --- admin analytics ------------------------------------------------------

def top_products(limit=5):
    return query(
        "SELECT name, slug, sold, price_cents FROM products ORDER BY sold DESC LIMIT ?",
        (limit,),
    )


def revenue_by_day(days=14):
    rows = query(
        """SELECT substr(created_at, 1, 10) AS day,
                  COALESCE(SUM(total_cents), 0) AS cents,
                  COUNT(*) AS orders
           FROM orders WHERE status != 'cancelled'
           GROUP BY day ORDER BY day DESC LIMIT ?""",
        (days,),
    )
    return list(reversed(rows))


def status_breakdown():
    rows = query("SELECT status, COUNT(*) AS n FROM orders GROUP BY status")
    counts = {"paid": 0, "shipped": 0, "cancelled": 0}
    for row in rows:
        counts[row["status"]] = row["n"]
    return counts


def add_contact(name, email, subject, message):
    return execute(
        "INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
        (name, email, subject, message),
    )


def recent_messages(limit=5):
    return query("SELECT * FROM contact_messages ORDER BY id DESC LIMIT ?", (limit,))


def unread_messages():
    return query("SELECT COUNT(*) AS n FROM contact_messages WHERE handled = 0", one=True)["n"]
