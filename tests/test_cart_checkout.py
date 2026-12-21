CHECKOUT = {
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
}


def add(client, csrf, product_id, quantity=1):
    # The token belongs to the session, so any page with a form carries it.
    return client.post(
        "/cart/add",
        data={"csrf_token": csrf("/login"), "product_id": product_id, "quantity": quantity},
    )


def test_add_to_cart_shows_in_bag(client, csrf, product_ids):
    add(client, csrf, product_ids["halo-headphones"])
    page = client.get("/cart").get_data(as_text=True)
    assert "Halo Headphones" in page
    assert "$249.00" in page


def test_quantity_can_be_updated(client, csrf, product_ids):
    add(client, csrf, product_ids["terra-mugs"], 2)
    client.post(
        "/cart/update",
        data={"csrf_token": csrf("/login"), "product_id": product_ids["terra-mugs"], "quantity": 4},
    )
    page = client.get("/cart").get_data(as_text=True)
    assert 'value="4"' in page


def test_remove_empties_the_bag(client, csrf, product_ids):
    add(client, csrf, product_ids["terra-mugs"])
    client.post(
        "/cart/remove",
        data={"csrf_token": csrf("/login"), "product_id": product_ids["terra-mugs"]},
    )
    assert "Nothing in here yet" in client.get("/cart").get_data(as_text=True)


def test_quantity_is_capped_at_stock(client, csrf, product_ids):
    add(client, csrf, product_ids["lumen-lamp"], 2)
    client.post(
        "/cart/update",
        data={"csrf_token": csrf("/login"), "product_id": product_ids["lumen-lamp"], "quantity": 19},
    )
    page = client.get("/cart").get_data(as_text=True)
    assert 'value="3"' in page


def test_checkout_creates_order_and_moves_stock(client, csrf, product_ids, db):
    add(client, csrf, product_ids["lumen-lamp"], 1)
    response = client.post("/checkout", data=dict(CHECKOUT, csrf_token=csrf("/checkout")))
    assert response.status_code == 302
    order = db.execute("SELECT * FROM orders").fetchone()
    assert order["subtotal_cents"] == 9900
    assert order["shipping_cents"] == 900  # $99 is under the $150 free-shipping line
    assert order["total_cents"] == 10800
    assert db.execute("SELECT stock FROM products WHERE id = ?", (product_ids["lumen-lamp"],)).fetchone()["stock"] == 2
    assert db.execute("SELECT COUNT(*) AS n FROM cart_items").fetchone()["n"] == 0
    assert db.execute("SELECT COUNT(*) AS n FROM payments").fetchone()["n"] == 1


def test_shipping_is_free_over_the_line(client, csrf, product_ids, db):
    add(client, csrf, product_ids["halo-headphones"], 1)  # $249
    client.post("/checkout", data=dict(CHECKOUT, csrf_token=csrf("/checkout")))
    order = db.execute("SELECT * FROM orders").fetchone()
    assert order["shipping_cents"] == 0
    assert order["total_cents"] == 24900


def test_checkout_rejects_a_declined_card(client, csrf, product_ids, db):
    add(client, csrf, product_ids["halo-headphones"])
    response = client.post(
        "/checkout", data=dict(CHECKOUT, csrf_token=csrf("/checkout"), card_number="4000 0000 0000 0002")
    )
    assert response.status_code == 400
    assert b"declined" in response.data
    assert db.execute("SELECT COUNT(*) AS n FROM orders").fetchone()["n"] == 0


def test_checkout_rejects_a_bad_postal_code(client, csrf, product_ids):
    add(client, csrf, product_ids["halo-headphones"])
    response = client.post("/checkout", data=dict(CHECKOUT, csrf_token=csrf("/checkout"), postal="abc"))
    assert response.status_code == 400
    assert b"valid postal code" in response.data


def test_checkout_never_trusts_a_client_price(client, csrf, product_ids, db):
    add(client, csrf, product_ids["halo-headphones"])
    response = client.post(
        "/checkout", data=dict(CHECKOUT, csrf_token=csrf("/checkout"), price="1", total_cents="1")
    )
    assert response.status_code == 302
    assert db.execute("SELECT total_cents FROM orders").fetchone()["total_cents"] == 24900


def test_stock_is_not_oversold(client, csrf, product_ids, db):
    db.execute("UPDATE products SET stock = 1 WHERE id = ?", (product_ids["halo-headphones"],))
    db.commit()
    add(client, csrf, product_ids["halo-headphones"], 1)
    db.execute("UPDATE products SET stock = 0 WHERE id = ?", (product_ids["halo-headphones"],))
    db.commit()
    response = client.post("/checkout", data=dict(CHECKOUT, csrf_token=csrf("/checkout")), follow_redirects=True)
    assert b"only has 0 left" in response.data or b"just sold out" in response.data
    assert db.execute("SELECT COUNT(*) AS n FROM orders").fetchone()["n"] == 0


def test_orders_are_private_to_their_owner(client, csrf, product_ids, db):
    import re

    add(client, csrf, product_ids["terra-mugs"])
    client.post("/checkout", data=dict(CHECKOUT, csrf_token=csrf("/checkout")))
    number = db.execute("SELECT number FROM orders").fetchone()["number"]
    assert client.get(f"/orders/{number}").status_code == 200

    stranger = client.application.test_client()
    token = re.search(
        r'name="csrf_token" value="([^"]+)"', stranger.get("/register").get_data(as_text=True)
    ).group(1)
    stranger.post(
        "/register",
        data={
            "csrf_token": token,
            "name": "Someone Else",
            "email": "stranger@example.com",
            "password": "another-long-password",
            "confirm": "another-long-password",
        },
    )
    assert stranger.get(f"/orders/{number}").status_code == 404


def test_api_cart_flow(client, product_ids):
    token = client.get("/api/v1/csrf").get_json()["csrf_token"]
    headers = {"X-CSRF-Token": token}
    response = client.post(
        "/api/v1/cart", json={"product_id": product_ids["terra-mugs"], "quantity": 2}, headers=headers
    )
    assert response.status_code == 201
    assert response.get_json()["data"]["item_count"] == 2
    assert client.get("/api/v1/cart").get_json()["data"]["subtotal_cents"] == 7800


def test_api_cart_rejects_bad_quantity(client):
    token = client.get("/api/v1/csrf").get_json()["csrf_token"]
    response = client.post(
        "/api/v1/cart", json={"product_id": 1, "quantity": 0}, headers={"X-CSRF-Token": token}
    )
    assert response.status_code == 400


def test_api_order_needs_a_session(client):
    assert client.get("/api/v1/orders").status_code == 401
    assert client.post("/api/v1/orders", json={}).status_code == 401


def test_api_order_creates_the_same_order(customer_client, db):
    token = customer_client.get("/api/v1/csrf").get_json()["csrf_token"]
    headers = {"X-CSRF-Token": token}
    product_id = db.execute("SELECT id FROM products LIMIT 1").fetchone()["id"]
    customer_client.post("/api/v1/cart", json={"product_id": product_id, "quantity": 1}, headers=headers)
    response = customer_client.post("/api/v1/orders", json=dict(CHECKOUT), headers=headers)
    assert response.status_code == 201
    assert response.get_json()["data"]["number"].startswith("KY-")
    assert db.execute("SELECT COUNT(*) AS n FROM orders").fetchone()["n"] == 1
