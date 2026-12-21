"""Admin dashboard: products, stock, orders and the audit trail."""

import json

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .db import execute, query
from .money import money
from .repo import (
    admin_stats, audit, categories, low_stock_products, order_by_number, order_items,
    recent_audit, recent_orders,
)
from .security import admin_required, current_user

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/")
@admin_required
def dashboard():
    return render_template(
        "admin/dashboard.html", stats=admin_stats(), orders=recent_orders(6),
        low_stock=low_stock_products(5), audit=recent_audit(6),
    )


@bp.get("/products")
@admin_required
def products():
    q = (request.args.get("q") or "").strip()[:80]
    if q:
        rows = query(
            """SELECT p.*, c.name AS category_name FROM products p
               JOIN categories c ON c.id = p.category_id
               WHERE p.name LIKE ? ORDER BY p.name LIMIT 100""",
            (f"%{q}%",),
        )
    else:
        rows = query(
            """SELECT p.*, c.name AS category_name FROM products p
               JOIN categories c ON c.id = p.category_id ORDER BY p.name LIMIT 100"""
        )
    return render_template("admin/products.html", products=rows, q=q)


def _product_form(values=None, errors=None):
    return render_template(
        "admin/product_form.html", categories=categories(), values=values or {}, errors=errors or {},
    )


def _read_form():
    values = {
        "name": (request.form.get("name") or "").strip()[:120],
        "slug": (request.form.get("slug") or "").strip().lower()[:120],
        "category_id": request.form.get("category_id", type=int),
        "price": (request.form.get("price") or "").strip(),
        "stock": (request.form.get("stock") or "").strip(),
        "summary": (request.form.get("summary") or "").strip()[:200],
        "description": (request.form.get("description") or "").strip()[:4000],
        "featured": 1 if request.form.get("featured") else 0,
    }
    errors = {}
    if len(values["name"]) < 2:
        errors["name"] = "Name is required."
    if not values["slug"].replace("-", "").isalnum():
        errors["slug"] = "Use lowercase letters, numbers and dashes."
    if not values["category_id"]:
        errors["category_id"] = "Pick a category."
    try:
        cents = round(float(values["price"]) * 100)
        if cents < 0 or cents > 100_000_00:
            raise ValueError
        values["price_cents"] = cents
    except ValueError:
        errors["price"] = "Enter a price like 149.00."
    try:
        values["stock"] = int(values["stock"])
        if values["stock"] < 0 or values["stock"] > 100_000:
            raise ValueError
    except ValueError:
        errors["stock"] = "Enter a stock count."
    return values, errors


@bp.route("/products/new", methods=("GET", "POST"))
@admin_required
def product_new():
    if request.method == "POST":
        values, errors = _read_form()
        if not errors:
            pid = execute(
                """INSERT INTO products (slug, name, category_id, price_cents, summary, description,
                                         specs, image, stock, featured)
                   VALUES (?, ?, ?, ?, ?, ?, '[]', ?, ?, ?)""",
                (values["slug"], values["name"], values["category_id"], values["price_cents"],
                 values["summary"], values["description"], f"/static/img/products/{values['slug']}.svg",
                 values["stock"], values["featured"]),
            )
            audit(current_user(), "product.create", "product", pid, values["name"])
            flash("Product created.", "success")
            return redirect(url_for("admin.products"))
        return _product_form(values, errors), 400
    return _product_form()


@bp.route("/products/<int:pid>/edit", methods=("GET", "POST"))
@admin_required
def product_edit(pid):
    row = query("SELECT * FROM products WHERE id = ?", (pid,), one=True)
    if row is None:
        abort(404)
    if request.method == "POST":
        values, errors = _read_form()
        if not errors:
            execute(
                """UPDATE products SET name = ?, slug = ?, category_id = ?, price_cents = ?,
                       summary = ?, description = ?, stock = ?, featured = ?,
                       updated_at = strftime('%Y-%m-%dT%H:%M:%fZ','now')
                   WHERE id = ?""",
                (values["name"], values["slug"], values["category_id"], values["price_cents"],
                 values["summary"], values["description"], values["stock"], values["featured"], pid),
            )
            audit(current_user(), "product.update", "product", pid, values["name"])
            flash("Product saved.", "success")
            return redirect(url_for("admin.products"))
        return _product_form(values, errors), 400
    values = dict(row)
    values["price"] = f"{row['price_cents'] / 100:.2f}"
    return _product_form(values)


@bp.post("/products/<int:pid>/stock")
@admin_required
def product_stock(pid):
    stock = request.form.get("stock", type=int)
    if stock is None or not 0 <= stock <= 100_000:
        abort(400, description="Invalid stock value.")
    execute(
        "UPDATE products SET stock = ?, updated_at = strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE id = ?",
        (stock, pid),
    )
    audit(current_user(), "product.stock", "product", pid, f"stock={stock}")
    flash("Stock updated.", "success")
    return redirect(url_for("admin.products"))


@bp.post("/products/<int:pid>/delete")
@admin_required
def product_delete(pid):
    row = query("SELECT name FROM products WHERE id = ?", (pid,), one=True)
    if row is None:
        abort(404)
    execute("DELETE FROM products WHERE id = ?", (pid,))
    audit(current_user(), "product.delete", "product", pid, row["name"])
    flash("Product removed.", "info")
    return redirect(url_for("admin.products"))


@bp.get("/orders")
@admin_required
def orders():
    status = request.args.get("status", "")
    if status in {"paid", "shipped", "cancelled"}:
        rows = query("SELECT * FROM orders WHERE status = ? ORDER BY id DESC LIMIT 100", (status,))
    else:
        rows = query("SELECT * FROM orders ORDER BY id DESC LIMIT 100")
    return render_template("admin/orders.html", orders=rows, status=status)


@bp.get("/orders/<number>")
@admin_required
def order(number):
    row = order_by_number(number)
    if row is None:
        abort(404)
    return render_template("admin/order.html", order=row, items=order_items(row["id"]))


@bp.post("/orders/<number>/status")
@admin_required
def order_status(number):
    status = request.form.get("status", "")
    if status not in {"paid", "shipped", "cancelled"}:
        abort(400, description="Unknown status.")
    row = order_by_number(number)
    if row is None:
        abort(404)
    execute("UPDATE orders SET status = ? WHERE id = ?", (status, row["id"]))
    audit(current_user(), "order.status", "order", number, f"{row['status']} -> {status}")
    flash(f"Order {number} marked {status}.", "success")
    return redirect(url_for("admin.order", number=number))


@bp.get("/audit")
@admin_required
def audit_log():
    rows = query("SELECT * FROM audit_log ORDER BY id DESC LIMIT 200")
    return render_template("admin/audit.html", rows=rows)
