"""The seeder runs from the container entrypoint on every start.

These tests drive the real command line, because the thing that broke was the
command the entrypoint runs, not a function inside it.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _seed(db_path, *args, env=None):
    import os

    environment = dict(os.environ)
    environment.pop("SEED_DEMO", None)
    environment.pop("DATABASE", None)
    environment.pop("ADMIN_EMAIL", None)
    environment.pop("ADMIN_PASSWORD", None)
    if env:
        environment.update(env)
    return subprocess.run(
        [sys.executable, str(ROOT / "seed.py"), "--database", str(db_path), *args],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=True,
    )


def _counts(db_path):
    import sqlite3

    conn = sqlite3.connect(str(db_path))
    try:
        return {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("products", "reviews", "orders", "contact_messages", "users")
        }
    finally:
        conn.close()


def test_default_seed_leaves_the_demo_content_out(tmp_path):
    db_path = tmp_path / "plain.sqlite3"
    _seed(db_path)

    counts = _counts(db_path)
    assert counts["products"] == 25
    assert counts["reviews"] == 0
    assert counts["orders"] == 0
    assert counts["contact_messages"] == 0
    assert counts["users"] == 0


def test_demo_seed_loads_the_history(tmp_path):
    db_path = tmp_path / "demo.sqlite3"
    _seed(db_path, "--demo")

    counts = _counts(db_path)
    assert counts["orders"] == 16
    assert counts["reviews"] > 0
    assert counts["contact_messages"] > 0
    assert counts["users"] >= 14


def test_demo_seed_is_idempotent(tmp_path):
    db_path = tmp_path / "demo-twice.sqlite3"
    _seed(db_path, "--demo")
    first = _counts(db_path)
    _seed(db_path, "--demo")
    assert _counts(db_path) == first


def test_restart_keeps_real_reviews_messages_and_stock(tmp_path):
    """What the container entrypoint does on every start must not undo a store."""
    import sqlite3

    db_path = tmp_path / "live.sqlite3"
    _seed(db_path, "--demo")

    conn = sqlite3.connect(str(db_path))
    product_id = conn.execute("SELECT id FROM products ORDER BY id LIMIT 1").fetchone()[0]
    conn.execute(
        "INSERT INTO reviews (product_id, author, rating, title, body) VALUES (?, ?, ?, ?, ?)",
        (product_id, "A Real Customer", 5, "Arrived fast", "Second order from them, still good."),
    )
    conn.execute(
        "INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
        ("A Real Customer", "real@example.com", "Where is my order?", "Placed it on Tuesday."),
    )
    conn.execute("UPDATE products SET stock = 3 WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()

    _seed(db_path)  # the entrypoint path: no --demo

    conn = sqlite3.connect(str(db_path))
    try:
        kept_review = conn.execute(
            "SELECT COUNT(*) FROM reviews WHERE author = 'A Real Customer'"
        ).fetchone()[0]
        kept_message = conn.execute(
            "SELECT COUNT(*) FROM contact_messages WHERE email = 'real@example.com'"
        ).fetchone()[0]
        stock = conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()[0]
        orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    finally:
        conn.close()

    assert kept_review == 1
    assert kept_message == 1
    assert stock == 3
    assert orders == 16  # no second batch of demo orders


def test_seed_demo_env_var_works(tmp_path):
    db_path = tmp_path / "env.sqlite3"
    _seed(db_path, env={"SEED_DEMO": "1"})
    assert _counts(db_path)["orders"] == 16
