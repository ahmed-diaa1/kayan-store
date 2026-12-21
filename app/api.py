"""JSON API v1.

Session cookie plus the X-CSRF-Token header for anything that writes, the same
rules the HTML forms follow. Every response is JSON, including errors.
"""

from flask import Blueprint, current_app, jsonify, request

from . import payments
from .money import shipping_for
from .repo import (
    add_to_cart, audit, cart_for, cart_items, cart_totals, create_order, list_products,
    order_by_number, order_items, orders_for_user, product_by_slug, set_cart_quantity, specs_of,
)
from .security import csrf_token, current_user

bp = Blueprint("api", __name__, url_prefix="/api/v1")


def error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


def _cart(create=False):
    token = request.cookies.get(current_app.config["CART_COOKIE"], "")
    user = current_user()
    return cart_for(token, user["id"] if user else None, create=create)


def _cart_payload(row):
    if row is None:
        return {"items": [], "item_count": 0, "subtotal_cents": 0, "shipping_cents": 0, "total_cents": 0}
    items = cart_items(row["id"])
    subtotal, count = cart_totals(items)
    shipping = shipping_for(subtotal)
    return {
        "items": [
            {
                "product_id": i["id"],
                "slug": i["slug"],
                "name": i["name"],
                "unit_price_cents": i["price_cents"],
                "quantity": i["quantity"],
                "line_total_cents": i["price_cents"] * i["quantity"],
            }
            for i in items
        ],
        "item_count": count,
        "subtotal_cents": subtotal,
        "shipping_cents": shipping,
        "total_cents": subtotal + shipping,
    }


@bp.get("/health")
def health():
    return jsonify({"status": "ok", "service": "kayan-store", "version": "1.0.0"})


@bp.get("/csrf")
def csrf():
    return jsonify({"csrf_token": csrf_token()})


@bp.get("/products")
def products():
    q = (request.args.get("q") or "").strip()[:80]
    cats = [c for c in request.args.getlist("category")][:6]
    sort = request.args.get("sort", "newest")
    page = max(1, request.args.get("page", type=int) or 1)
    per_page = min(48, max(1, request.args.get("per_page", type=int) or 12))
    lo = request.args.get("min_cents", type=int)
    hi = request.args.get("max_cents", type=int)

    rows, total = list_products(q=q, cats=cats, lo=lo, hi=hi, sort=sort, page=page, per_page=per_page)
    return jsonify(
        {
            "data": [
                {
                    "id": p["id"],
                    "slug": p["slug"],
                    "name": p["name"],
                    "category": p["category_name"],
                    "price_cents": p["price_cents"],
                    "stock": p["stock"],
                    "summary": p["summary"],
                    "image": p["image"],
                }
                for p in rows
            ],
            "meta": {"total": total, "page": page, "per_page": per_page},
        }
    )


@bp.get("/products/<slug>")
def product(slug):
    row = product_by_slug(slug)
    if row is None:
        return error("not_found", "No product with that slug.", 404)
    return jsonify(
        {
            "data": {
                "id": row["id"],
                "slug": row["slug"],
                "name": row["name"],
                "category": row["category_name"],
                "price_cents": row["price_cents"],
                "stock": row["stock"],
                "summary": row["summary"],
                "description": row["description"],
                "specs": specs_of(row),
                "image": row["image"],
            }
        }
    )


@bp.get("/cart")
def get_cart():
    return jsonify({"data": _cart_payload(_cart())})


@bp.post("/cart")
def post_cart():
    payload = request.get_json(silent=True) or {}
    product_id = payload.get("product_id")
    quantity = payload.get("quantity", 1)
    if not isinstance(product_id, int) or not isinstance(quantity, int) or not 1 <= quantity <= 20:
        return error("invalid_request", "product_id and a quantity of 1-20 are required.", 400)
    from .repo import product_by_id

    item = product_by_id(product_id)
    if item is None:
        return error("not_found", "No such product.", 404)
    if item["stock"] < quantity:
        return error("out_of_stock", f"Only {item['stock']} left.", 409)
    row = _cart(create=True)
    add_to_cart(row["id"], product_id, quantity)
    response = jsonify({"data": _cart_payload(row)})
    response.set_cookie(
        current_app.config["CART_COOKIE"], row["token"], httponly=True, samesite="Lax",
        max_age=60 * 60 * 24 * 30, secure=current_app.config["SESSION_COOKIE_SECURE"], path="/",
    )
    return response, 201


@bp.post("/cart/update")
def update_cart():
    payload = request.get_json(silent=True) or {}
    product_id = payload.get("product_id")
    quantity = payload.get("quantity")
    if not isinstance(product_id, int) or not isinstance(quantity, int) or not 0 <= quantity <= 20:
        return error("invalid_request", "product_id and quantity 0-20 are required.", 400)
    row = _cart()
    if row is None:
        return error("empty_cart", "There is no cart yet.", 404)
    set_cart_quantity(row["id"], product_id, quantity)
    return jsonify({"data": _cart_payload(row)})


@bp.post("/orders")
def create_order_endpoint():
    user = current_user()
    if user is None:
        return error("unauthorized", "Sign in before checking out.", 401)
    row = _cart()
    items = cart_items(row["id"]) if row else []
    if not items:
        return error("empty_cart", "Your cart is empty.", 400)

    payload = request.get_json(silent=True) or {}
    required = ("name", "line1", "city", "postal", "country", "card_number", "exp_month", "exp_year", "cvc")
    missing = [f for f in required if not str(payload.get(f, "")).strip()]
    if missing:
        return error("invalid_request", f"Missing fields: {', '.join(missing)}.", 400)

    card = payments.validate(
        payload["card_number"], payload["exp_month"], payload["exp_year"], payload["cvc"]
    )
    if not card["ok"]:
        return error("payment_declined", card["error"], 402)

    subtotal, _ = cart_totals(items)
    try:
        number = create_order(
            user_id=user["id"],
            cart_id=row["id"],
            email=payload.get("email") or user["email"],
            items=items,
            ship={k: str(payload[k]).strip() for k in ("name", "line1", "city", "postal", "country")},
            card=card,
            subtotal=subtotal,
            shipping=shipping_for(subtotal),
        )
    except ValueError as exc:
        return error("out_of_stock", str(exc), 409)

    order = order_by_number(number)
    audit(user, "order.create.api", "order", number, f"{order['total_cents']} cents")
    return jsonify({"data": {"number": number, "total_cents": order["total_cents"], "status": order["status"]}}), 201


@bp.get("/orders")
def list_orders():
    user = current_user()
    if user is None:
        return error("unauthorized", "Sign in to see your orders.", 401)
    rows = orders_for_user(user["id"])
    return jsonify(
        {
            "data": [
                {
                    "number": o["number"],
                    "status": o["status"],
                    "total_cents": o["total_cents"],
                    "created_at": o["created_at"],
                    "items": [
                        {"name": i["name"], "quantity": i["quantity"], "unit_price_cents": i["unit_price_cents"]}
                        for i in order_items(o["id"])
                    ],
                }
                for o in rows
            ]
        }
    )
