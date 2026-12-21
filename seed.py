"""Create the schema and load the catalogue.

    python seed.py

The admin account comes from ADMIN_EMAIL / ADMIN_PASSWORD. Without them a
random password is generated and printed once, so no working credential is
ever committed to the repository.
"""

import json
import os
import secrets
import sys
from pathlib import Path

from app import create_app
from app.db import connect, init_db
from app.security import hash_password

CATEGORIES = [
    ("audio", "Audio", 1),
    ("workspace", "Workspace", 2),
    ("lighting", "Lighting", 3),
    ("home", "Home", 4),
    ("everyday", "Everyday", 5),
]

PRODUCTS = [
    {
        "slug": "halo-over-ear-headphones",
        "name": "Halo Over-Ear Headphones",
        "category": "audio",
        "price": 24900,
        "stock": 14,
        "featured": 1,
        "summary": "Closed-back headphones with a warm, unhurried low end.",
        "description": (
            "Forty millimetre drivers in a machined aluminium frame, tuned for long "
            "listening rather than a quick demo. The pads are replaceable and the cable "
            "detaches, so the part that wears out first is the part you can change."
        ),
        "specs": [["Driver", "40 mm dynamic"], ["Impedance", "32 ohm"], ["Battery", "38 h"], ["Weight", "268 g"]],
    },
    {
        "slug": "pebble-wireless-earbuds",
        "name": "Pebble Wireless Earbuds",
        "category": "audio",
        "price": 12900,
        "stock": 32,
        "featured": 1,
        "summary": "Small buds that stay put, with a case the size of a matchbox.",
        "description": (
            "Six hours on a charge and three more rounds in the case. Touch controls are "
            "deliberately simple: one tap to pause, hold to switch to transparency. "
            "Nothing buried three menus deep."
        ),
        "specs": [["Driver", "10 mm"], ["Battery", "6 h + 18 h"], ["Water", "IPX4"], ["Case", "USB-C"]],
    },
    {
        "slug": "monolith-bookshelf-speaker",
        "name": "Monolith Bookshelf Speaker",
        "category": "audio",
        "price": 18900,
        "stock": 9,
        "featured": 0,
        "summary": "A single speaker for a desk or a shelf, with a real wooden cabinet.",
        "description": (
            "MDF cabinet wrapped in walnut veneer, a 4-inch woofer and a silk dome tweeter. "
            "Runs from Bluetooth, a 3.5 mm cable or USB-C. It is one speaker, not a pair, "
            "and that is the point."
        ),
        "specs": [["Woofer", '4"'], ["Tweeter", '1" silk dome'], ["Inputs", "BT 5.3, 3.5 mm, USB-C"], ["Power", "40 W"]],
    },
    {
        "slug": "slate-mechanical-keyboard",
        "name": "Slate Mechanical Keyboard",
        "category": "workspace",
        "price": 15900,
        "stock": 21,
        "featured": 1,
        "summary": "A 65% board with a heavy steel plate and quiet tactile switches.",
        "description": (
            "Aluminium case, gasket mount, and switches that bottom out softly enough for a "
            "shared room. Hot-swap sockets mean the switches are a choice, not a commitment. "
            "Wired USB-C only, because a keyboard should not need charging."
        ),
        "specs": [["Layout", "65%"], ["Switches", "Tactile, hot-swap"], ["Case", "Aluminium"], ["Cable", "USB-C braided"]],
    },
    {
        "slug": "glide-ergonomic-mouse",
        "name": "Glide Ergonomic Mouse",
        "category": "workspace",
        "price": 7900,
        "stock": 40,
        "featured": 0,
        "summary": "An upright mouse that keeps the wrist off the desk.",
        "description": (
            "A 55 degree tilt, six buttons and a silent scroll wheel. The shape takes a day "
            "to get used to and then the flat mouse feels wrong. Charges over USB-C and "
            "works while charging."
        ),
        "specs": [["Sensor", "4000 DPI"], ["Buttons", "6"], ["Battery", "70 h"], ["Connection", "2.4 GHz + USB-C"]],
    },
    {
        "slug": "arc-monitor-stand",
        "name": "Arc Monitor Stand",
        "category": "workspace",
        "price": 11900,
        "stock": 12,
        "featured": 0,
        "summary": "Solid oak riser with room underneath for a keyboard.",
        "description": (
            "Holds up to 20 kg and lifts the screen to eye level. The gap underneath is "
            "sized for a full keyboard and a notebook, which is the whole reason it exists."
        ),
        "specs": [["Material", "Solid oak"], ["Width", "60 cm"], ["Load", "20 kg"], ["Finish", "Hardwax oil"]],
    },
    {
        "slug": "lumen-desk-lamp",
        "name": "Lumen Desk Lamp",
        "category": "lighting",
        "price": 9900,
        "stock": 26,
        "featured": 1,
        "summary": "Warm light on a weighted base, dimmable to a candle.",
        "description": (
            "2700 K to 4000 K, stepless dimming, and a shade that cuts the glare where it "
            "matters. The arm stays where you put it because the joints are metal, not friction "
            "plastic."
        ),
        "specs": [["Colour", "2700-4000 K"], ["Output", "520 lm"], ["Height", "46 cm"], ["Control", "Touch dial"]],
    },
    {
        "slug": "halo-pendant-light",
        "name": "Halo Pendant Light",
        "category": "lighting",
        "price": 13900,
        "stock": 7,
        "featured": 0,
        "summary": "A ring of even light for a dining table.",
        "description": (
            "Powder-coated steel ring with a diffused underside, so you see the light and not "
            "the diodes. Comes with two metres of braided cable and a ceiling plate."
        ),
        "specs": [["Diameter", "45 cm"], ["Colour", "2700 K"], ["Cable", "2 m"], ["Fitting", "E27 ceiling plate"]],
    },
    {
        "slug": "drift-lounge-chair",
        "name": "Drift Lounge Chair",
        "category": "home",
        "price": 44900,
        "stock": 4,
        "featured": 1,
        "summary": "Low, wide and built to be sat in for an hour.",
        "description": (
            "Solid ash frame with a canvas sling that gives a little. Flat-packs into two "
            "pieces and goes together with four bolts and one hex key, which is included "
            "and stays with the chair."
        ),
        "specs": [["Frame", "Solid ash"], ["Cover", "Cotton canvas"], ["Seat height", "38 cm"], ["Assembly", "4 bolts"]],
    },
    {
        "slug": "terra-mug-set",
        "name": "Terra Mug Set",
        "category": "home",
        "price": 3900,
        "stock": 58,
        "featured": 0,
        "summary": "Two stoneware mugs, glazed inside and raw outside.",
        "description": (
            "Thrown in small batches, so the two mugs are close but never identical. Thick "
            "walls hold heat, the handle fits two fingers and a thumb. Dishwasher safe."
        ),
        "specs": [["Material", "Stoneware"], ["Volume", "320 ml"], ["Pieces", "2"], ["Care", "Dishwasher safe"]],
    },
    {
        "slug": "field-canvas-backpack",
        "name": "Field Canvas Backpack",
        "category": "everyday",
        "price": 12900,
        "stock": 18,
        "featured": 0,
        "summary": "Waxed canvas, a padded sleeve and no logos.",
        "description": (
            "Twenty litres, a laptop sleeve that fits a 16-inch machine, and two side pockets "
            "that actually take a bottle. The waxed canvas softens and darkens with use, which "
            "is either the point or a problem depending on your taste."
        ),
        "specs": [["Volume", "20 L"], ["Laptop", "Up to 16 inch"], ["Material", "Waxed canvas"], ["Straps", "Padded, adjustable"]],
    },
    {
        "slug": "meridian-steel-watch",
        "name": "Meridian Steel Watch",
        "category": "everyday",
        "price": 21900,
        "stock": 11,
        "featured": 0,
        "summary": "A quiet field watch with a sapphire crystal.",
        "description": (
            "38 mm brushed steel case, a domed sapphire crystal and a movement you can see "
            "through the back. The strap is quick-release, so changing it takes five seconds "
            "and no tools."
        ),
        "specs": [["Case", "38 mm steel"], ["Crystal", "Sapphire"], ["Movement", "Automatic"], ["Water", "100 m"]],
    },
]


def seed(db_path: str) -> None:
    conn = connect(db_path)
    init_db(conn)

    for slug, name, order in CATEGORIES:
        conn.execute(
            "INSERT OR IGNORE INTO categories (slug, name, sort_order) VALUES (?, ?, ?)",
            (slug, name, order),
        )
    cat_ids = {row["slug"]: row["id"] for row in conn.execute("SELECT id, slug FROM categories")}

    for item in PRODUCTS:
        conn.execute(
            """INSERT INTO products (slug, name, category_id, price_cents, summary, description,
                                     specs, image, stock, featured)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT (slug) DO UPDATE SET
                   name = excluded.name,
                   category_id = excluded.category_id,
                   price_cents = excluded.price_cents,
                   summary = excluded.summary,
                   description = excluded.description,
                   specs = excluded.specs,
                   image = excluded.image""",
            (
                item["slug"], item["name"], cat_ids[item["category"]], item["price"],
                item["summary"], item["description"], json.dumps(item["specs"]),
                f"/static/img/products/{item['slug']}.svg", item["stock"], item["featured"],
            ),
        )
    conn.commit()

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

    counts = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    conn.close()
    print(f"seeded {counts} products at {db_path}")


if __name__ == "__main__":
    target = os.environ.get("DATABASE") or str(Path(__file__).parent / "instance" / "kayan.sqlite3")
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    seed(target)
