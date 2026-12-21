def test_dashboard_shows_totals(admin_client):
    page = admin_client.get("/admin/").get_data(as_text=True)
    assert "Revenue" in page
    assert "Recent orders" in page


def test_product_can_be_created(admin_client, csrf, db):
    response = admin_client.post(
        "/admin/products/new",
        data={
            "csrf_token": csrf("/admin/products/new"),
            "name": "Aria Speaker",
            "slug": "aria-speaker",
            "category_id": 1,
            "price": "179.50",
            "stock": "8",
            "summary": "A small speaker.",
            "description": "A small speaker with a wooden case.",
        },
    )
    assert response.status_code == 302
    row = db.execute("SELECT price_cents, stock FROM products WHERE slug = 'aria-speaker'").fetchone()
    assert row["price_cents"] == 17950
    assert row["stock"] == 8


def test_invalid_product_is_refused(admin_client, csrf):
    response = admin_client.post(
        "/admin/products/new",
        data={
            "csrf_token": csrf("/admin/products/new"),
            "name": "",
            "slug": "Bad Slug",
            "category_id": 1,
            "price": "free",
            "stock": "-4",
        },
    )
    assert response.status_code == 400
    assert b"Name is required" in response.data


def test_stock_can_be_set(admin_client, csrf, product_ids, db):
    admin_client.post(
        "/admin/products/{}/stock".format(product_ids["lumen-lamp"]),
        data={"csrf_token": csrf("/admin/products"), "stock": 25},
    )
    assert db.execute("SELECT stock FROM products WHERE id = ?", (product_ids["lumen-lamp"],)).fetchone()["stock"] == 25


def test_product_can_be_deleted(admin_client, csrf, product_ids, db):
    admin_client.post(
        "/admin/products/{}/delete".format(product_ids["terra-mugs"]),
        data={"csrf_token": csrf("/admin/products")},
    )
    assert db.execute("SELECT COUNT(*) AS n FROM products WHERE id = ?", (product_ids["terra-mugs"],)).fetchone()["n"] == 0


def test_order_status_can_be_changed(admin_client, csrf, client, product_ids, db):
    client.post(
        "/cart/add",
        data={"csrf_token": csrf("/login"), "product_id": product_ids["terra-mugs"], "quantity": 1},
    )
    client.post(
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
    number = db.execute("SELECT number FROM orders").fetchone()["number"]
    admin_client.post(
        f"/admin/orders/{number}/status",
        data={"csrf_token": csrf("/admin/orders"), "status": "shipped"},
    )
    assert db.execute("SELECT status FROM orders WHERE number = ?", (number,)).fetchone()["status"] == "shipped"


def test_admin_changes_are_logged(admin_client, csrf, db):
    admin_client.post(
        "/admin/products/{}/stock".format(1),
        data={"csrf_token": csrf("/admin/products"), "stock": 7},
    )
    actions = [row["action"] for row in db.execute("SELECT action FROM audit_log").fetchall()]
    assert "product.stock" in actions
    assert "user.login" in actions


def _add_orders(db, count, prefix="KY-TEST", status="paid"):
    for index in range(count):
        db.execute(
            """INSERT INTO orders (number, email, status, subtotal_cents, shipping_cents,
                                   total_cents, ship_name, ship_line1, ship_city, ship_postal,
                                   ship_country)
               VALUES (?, 'layla@example.com', ?, 1000, 0, 1000, 'Layla Hassan',
                       '14 Sharia 26 July', 'Cairo', '11511', 'Egypt')""",
            (f"{prefix}-{index:05d}", status),
        )
    db.commit()


def test_admin_orders_are_paginated(admin_client, db):
    _add_orders(db, 30)

    first = admin_client.get("/admin/orders").get_data(as_text=True)
    assert first.count('href="/admin/orders/KY-TEST-') == 25
    assert "Page 1 of 2" in first
    assert "30 orders" in first
    assert "Previous" not in first

    second = admin_client.get("/admin/orders?page=2").get_data(as_text=True)
    assert second.count('href="/admin/orders/KY-TEST-') == 5
    assert "Page 2 of 2" in second
    assert "Next" not in second


def test_admin_orders_page_past_the_end_lands_on_the_last_page(admin_client, db):
    _add_orders(db, 12)
    page = admin_client.get("/admin/orders?page=99").get_data(as_text=True)
    assert "Page 1 of 1" in page
    assert page.count('href="/admin/orders/KY-TEST-') == 12


def test_admin_orders_pager_keeps_the_status_filter(admin_client, db):
    _add_orders(db, 30, prefix="KY-SHIP", status="shipped")
    _add_orders(db, 3, prefix="KY-PAID", status="paid")

    filtered = admin_client.get("/admin/orders?status=shipped&page=2").get_data(as_text=True)
    assert filtered.count('href="/admin/orders/KY-SHIP-') == 5
    assert 'href="/admin/orders/KY-PAID-' not in filtered
    assert "30 orders" in filtered
    assert 'href="/admin/orders?status=shipped&amp;page=1"' in filtered


def test_unknown_status_filter_is_ignored(admin_client, db):
    _add_orders(db, 2)
    page = admin_client.get("/admin/orders?status=refunded").get_data(as_text=True)
    assert page.count('href="/admin/orders/KY-TEST-') == 2
