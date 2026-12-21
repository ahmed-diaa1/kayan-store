"""Public storefront: catalogue, cart, checkout and order history."""

from flask import (
    Blueprint, abort, current_app, flash, make_response, redirect, render_template,
    request, session, url_for,
)

from . import payments
from .money import FREE_SHIPPING_CENTS, money, shipping_for
from .repo import (
    add_contact, add_review, add_to_cart, audit, cart_for, cart_items, cart_totals, categories,
    create_order, list_products, order_by_number, order_items, orders_for_user, price_bounds,
    product_by_id, product_by_slug, rating_summary, ratings_map, related_products,
    reviews_for, set_cart_quantity, specs_of,
)
from .security import current_user, login_required

bp = Blueprint("store", __name__)

PER_PAGE = 9


def cart(create=False):
    token = request.cookies.get(current_app.config["CART_COOKIE"], "")
    user = current_user()
    row = cart_for(token, user["id"] if user else None, create=create)
    if row is not None:
        from flask import g

        g.cart = row
    return row


def _remember_cart(response, row):
    response.set_cookie(
        current_app.config["CART_COOKIE"], row["token"],
        max_age=60 * 60 * 24 * 30, httponly=True, samesite="Lax",
        secure=current_app.config["SESSION_COOKIE_SECURE"], path="/",
    )
    return response


@bp.get("/")
def home():
    featured, _ = list_products(featured=1, sort="curated", per_page=4)
    newest, _ = list_products(sort="newest", per_page=3)
    ratings = ratings_map([p["id"] for p in list(featured) + list(newest)])
    return render_template("store/home.html", featured=featured, newest=newest, ratings=ratings)


def _int_arg(name, default=None):
    raw = request.args.get(name, "").strip()
    if raw == "":
        return default
    try:
        return max(0, int(raw))
    except ValueError:
        return default


def _price_arg(name):
    """The filter inputs are in whole dollars; money is stored in cents."""
    dollars = _int_arg(name)
    return None if dollars is None else dollars * 100


@bp.get("/products")
def products():
    q = (request.args.get("q") or "").strip()[:80]
    cats = [c for c in request.args.getlist("category") if c.isalnum() or "-" in c][:6]
    lo = _price_arg("min")
    hi = _price_arg("max")
    sort = request.args.get("sort", "newest")
    page = _int_arg("page", 1) or 1

    rows, total = list_products(q=q, cats=cats, lo=lo, hi=hi, sort=sort, page=page, per_page=PER_PAGE)
    pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
    ratings = ratings_map([row["id"] for row in rows])
    lo_bound, hi_bound = price_bounds()
    return render_template(
        "store/products.html",
        products=rows, total=total, page=page, pages=pages, q=q, cats=cats,
        lo=lo, hi=hi, sort=sort, categories=categories(), lo_bound=lo_bound, hi_bound=hi_bound,
        ratings=ratings,
    )


@bp.get("/product/<slug>")
def product(slug):
    row = product_by_slug(slug)
    if row is None:
        abort(404)
    user = current_user()
    already = None
    if user:
        from .db import query

        already = query(
            "SELECT 1 FROM reviews WHERE product_id = ? AND user_id = ?", (row["id"], user["id"]), one=True
        )
    return render_template(
        "store/product.html",
        product=row, specs=specs_of(row), related=related_products(row),
        summary=rating_summary(row["id"]), reviews=reviews_for(row["id"]),
        can_review=user is not None and already is None, review_errors={}, review_values={},
    )


@bp.post("/product/<slug>/review")
@login_required
def add_product_review(slug):
    row = product_by_slug(slug)
    if row is None:
        abort(404)
    user = current_user()
    from .db import query

    if query("SELECT 1 FROM reviews WHERE product_id = ? AND user_id = ?", (row["id"], user["id"]), one=True):
        flash("You have already reviewed this product.", "info")
        return redirect(url_for("store.product", slug=slug))

    values = {
        "rating": request.form.get("rating", ""),
        "title": (request.form.get("title") or "").strip()[:80],
        "body": (request.form.get("body") or "").strip()[:2000],
    }
    errors = {}
    try:
        rating = int(values["rating"])
        if not 1 <= rating <= 5:
            raise ValueError
    except (TypeError, ValueError):
        rating = 0
        errors["rating"] = "Pick a rating from one to five stars."
    if len(values["title"]) < 3:
        errors["title"] = "Give the review a short title."
    if len(values["body"]) < 10:
        errors["body"] = "Write a sentence or two."

    if errors:
        return render_template(
            "store/product.html",
            product=row, specs=specs_of(row), related=related_products(row),
            summary=rating_summary(row["id"]), reviews=reviews_for(row["id"]),
            can_review=True, review_errors=errors, review_values=values,
        ), 400

    add_review(row["id"], user["id"], user["name"], rating, values["title"], values["body"])
    audit(user, "review.create", "product", row["id"], f"{rating} stars")
    flash("Thank you, your review is up.", "success")
    return redirect(url_for("store.product", slug=slug))


@bp.get("/cart")
def view_cart():
    row = cart()
    items = cart_items(row["id"]) if row else []
    subtotal, _ = cart_totals(items)
    return render_template(
        "store/cart.html", items=items, subtotal=subtotal,
        shipping=shipping_for(subtotal), free_at=FREE_SHIPPING_CENTS,
    )


@bp.post("/cart/add")
def cart_add():
    row = cart(create=True)
    product_id = request.form.get("product_id", type=int)
    quantity = request.form.get("quantity", type=int) or 1
    item = product_by_id(product_id) if product_id else None
    if item is None:
        abort(400, description="Unknown product.")
    quantity = max(1, min(20, quantity))
    if item["stock"] <= 0:
        flash(f"{item['name']} is out of stock.", "error")
    else:
        add_to_cart(row["id"], item["id"], min(quantity, item["stock"]))
        flash(f"{item['name']} added to your bag.", "success")
    response = redirect(url_for("store.view_cart")) if request.form.get("go") == "cart" else redirect(
        request.form.get("next") or url_for("store.view_cart")
    )
    return _remember_cart(response, row)


@bp.post("/cart/update")
def cart_update():
    row = cart()
    if row is None:
        return redirect(url_for("store.view_cart"))
    product_id = request.form.get("product_id", type=int)
    quantity = request.form.get("quantity", type=int) or 0
    if product_id:
        item = product_by_id(product_id)
        if item and quantity > item["stock"]:
            quantity = item["stock"]
            flash(f"Only {item['stock']} left of {item['name']}.", "info")
        set_cart_quantity(row["id"], product_id, max(0, min(20, quantity)))
    return redirect(url_for("store.view_cart"))


@bp.post("/cart/remove")
def cart_remove():
    row = cart()
    product_id = request.form.get("product_id", type=int)
    if row and product_id:
        set_cart_quantity(row["id"], product_id, 0)
    return redirect(url_for("store.view_cart"))


CHECKOUT_FIELDS = ("name", "line1", "city", "postal", "country", "email")


def _checkout_values(form):
    return {f: (form.get(f) or "").strip()[:120] for f in CHECKOUT_FIELDS}


def _validate_shipping(values):
    errors = {}
    if len(values["name"]) < 2:
        errors["name"] = "Enter the recipient name."
    if len(values["line1"]) < 4:
        errors["line1"] = "Enter the street address."
    if len(values["city"]) < 2:
        errors["city"] = "Enter the city."
    if not values["postal"].replace(" ", "").isdigit() or not 3 <= len(values["postal"]) <= 10:
        errors["postal"] = "Enter a valid postal code."
    if len(values["country"]) < 2:
        errors["country"] = "Enter the country."
    from .security import email_problem

    problem = email_problem(values["email"])
    if problem:
        errors["email"] = problem
    return errors


@bp.route("/checkout", methods=("GET", "POST"))
def checkout():
    row = cart()
    items = cart_items(row["id"]) if row else []
    if not items:
        flash("Your bag is empty.", "info")
        return redirect(url_for("store.products"))

    subtotal, _ = cart_totals(items)
    shipping = shipping_for(subtotal)
    user = current_user()
    values = {"name": user["name"] if user else "", "email": user["email"] if user else "",
              "line1": "", "city": "", "postal": "", "country": "Egypt"}
    errors = {}

    if request.method == "POST":
        values = _checkout_values(request.form)
        errors = _validate_shipping(values)

        # Prices and stock come from the database, never from the form.
        for item in items:
            if item["quantity"] > item["stock"]:
                errors["stock"] = f"{item['name']} only has {item['stock']} left."

        card = payments.validate(
            request.form.get("card_number", ""),
            request.form.get("exp_month", ""),
            request.form.get("exp_year", ""),
            request.form.get("cvc", ""),
        )
        if not card["ok"]:
            errors["card"] = card["error"]

        if not errors:
            try:
                number = create_order(
                    user_id=user["id"] if user else None,
                    cart_id=row["id"],
                    email=values["email"],
                    items=items,
                    ship={k: values[k] for k in ("name", "line1", "city", "postal", "country")},
                    card=card,
                    subtotal=subtotal,
                    shipping=shipping,
                )
            except ValueError as exc:
                flash(str(exc), "error")
                return redirect(url_for("store.view_cart"))
            audit(user, "order.create", "order", number, money(subtotal + shipping))
            # A guest has no account, so the signed session is what proves the
            # order belongs to this browser. Without it the number alone is not
            # enough to read someone else's order.
            placed = session.get("orders", [])
            session["orders"] = (placed + [number])[-20:]
            return redirect(url_for("store.order", number=number))

    return render_template(
        "store/checkout.html", items=items, subtotal=subtotal, shipping=shipping,
        total=subtotal + shipping, values=values, errors=errors,
    ), (400 if errors else 200)


@bp.get("/orders/<number>")
def order(number):
    row = order_by_number(number)
    if row is None:
        abort(404)
    user = current_user()
    owns = user is not None and row["user_id"] == user["id"]
    is_admin = user is not None and user["role"] == "admin"
    guest_owns = number in session.get("orders", [])
    if not (owns or is_admin or guest_owns):
        abort(404)
    return render_template("store/order.html", order=row, items=order_items(row["id"]))


@bp.get("/account/orders")
@login_required
def account_orders():
    user = current_user()
    return render_template("account/orders.html", orders=orders_for_user(user["id"]))


@bp.get("/about")
def about():
    return render_template("store/about.html")


@bp.route("/contact", methods=("GET", "POST"))
def contact():
    values = {"name": "", "email": "", "subject": "", "message": ""}
    errors = {}
    if request.method == "POST":
        values = {k: (request.form.get(k) or "").strip()[:2000] for k in values}
        if len(values["name"]) < 2:
            errors["name"] = "Tell us your name."
        from .security import email_problem

        problem = email_problem(values["email"])
        if problem:
            errors["email"] = problem
        if len(values["subject"]) < 3:
            errors["subject"] = "Add a subject."
        if len(values["message"]) < 10:
            errors["message"] = "Tell us a little more."
        if not errors:
            add_contact(values["name"], values["email"], values["subject"], values["message"])
            audit(current_user(), "contact.create", "message", "", values["subject"])
            flash("Message sent. We answer within one working day.", "success")
            return redirect(url_for("store.contact"))
        return render_template("store/contact.html", values=values, errors=errors), 400
    return render_template("store/contact.html", values=values, errors=errors)


@bp.get("/returns")
def returns():
    return render_template("store/returns.html")


@bp.get("/terms")
def terms():
    return render_template("store/terms.html")
