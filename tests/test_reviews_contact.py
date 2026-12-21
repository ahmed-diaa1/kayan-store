from app.db import get_db


def test_reviews_show_on_the_product_page(client):
    page = client.get("/product/halo-headphones").get_data(as_text=True)
    assert "Mostafa Adel" in page
    assert "4.5 out of 5" in page


def test_rating_appears_on_the_catalogue(client):
    page = client.get("/products").get_data(as_text=True)
    assert "4.5" in page


def test_only_signed_in_customers_can_review(client):
    response = client.post(
        "/product/halo-headphones/review", data={"rating": "5", "title": "Great", "body": "A long enough body."}
    )
    assert response.status_code in (302, 400)


def test_a_customer_can_leave_one_review(client, csrf, sign_in, db):
    sign_in("layla@example.com", "correct-horse-battery")
    response = client.post(
        "/product/halo-headphones/review",
        data={
            "csrf_token": csrf("/login"),
            "rating": "4",
            "title": "Solid pair",
            "body": "Wore them on a long flight and they were comfortable.",
        },
    )
    assert response.status_code == 302
    row = db.execute("SELECT COUNT(*) AS n FROM reviews WHERE author = 'Layla Hassan'").fetchone()
    assert row["n"] == 1

    # The same customer cannot review it twice.
    client.post(
        "/product/halo-headphones/review",
        data={"csrf_token": csrf("/login"), "rating": "5", "title": "Again", "body": "Trying a second time."},
    )
    assert db.execute("SELECT COUNT(*) AS n FROM reviews WHERE author = 'Layla Hassan'").fetchone()["n"] == 1


def test_review_validation(client, csrf, sign_in):
    sign_in("layla@example.com", "correct-horse-battery")
    response = client.post(
        "/product/terra-mugs/review",
        data={"csrf_token": csrf("/login"), "rating": "9", "title": "x", "body": "short"},
    )
    assert response.status_code == 400
    assert b"one to five stars" in response.data


def test_review_body_is_escaped(client, csrf, sign_in):
    sign_in("layla@example.com", "correct-horse-battery")
    client.post(
        "/product/terra-mugs/review",
        data={
            "csrf_token": csrf("/login"),
            "rating": "5",
            "title": "<script>alert(1)</script>",
            "body": "A perfectly normal review body that happens to be long.",
        },
    )
    page = client.get("/product/terra-mugs").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_contact_form_stores_a_message(client, csrf, db):
    response = client.post(
        "/contact",
        data={
            "csrf_token": csrf("/contact"),
            "name": "Omar Adel",
            "email": "omar@example.com",
            "subject": "Where is my order",
            "message": "Order KY-2026-00002 has not arrived yet.",
        },
    )
    assert response.status_code == 302
    row = db.execute("SELECT * FROM contact_messages").fetchone()
    assert row["subject"] == "Where is my order"


def test_contact_form_validates(client, csrf):
    response = client.post(
        "/contact", data={"csrf_token": csrf("/contact"), "name": "O", "email": "nope", "subject": "", "message": "hi"}
    )
    assert response.status_code == 400
    assert b"valid email" in response.data


def test_policy_pages_exist(client):
    for path in ("/about", "/contact", "/returns", "/terms"):
        assert client.get(path).status_code == 200


def test_sold_count_goes_up_with_an_order(client, csrf, product_ids, db):
    before = db.execute("SELECT sold FROM products WHERE id = ?", (product_ids["terra-mugs"],)).fetchone()["sold"]
    client.post(
        "/cart/add",
        data={"csrf_token": csrf("/login"), "product_id": product_ids["terra-mugs"], "quantity": 2},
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
    after = db.execute("SELECT sold FROM products WHERE id = ?", (product_ids["terra-mugs"],)).fetchone()["sold"]
    assert after == before + 2


def test_admin_dashboard_and_messages(admin_client, csrf, client, db):
    client.post(
        "/contact",
        data={
            "csrf_token": csrf("/contact"),
            "name": "Omar Adel",
            "email": "omar@example.com",
            "subject": "Question",
            "message": "Does the lamp come with a bulb?",
        },
    )
    page = admin_client.get("/admin/").get_data(as_text=True)
    assert "Average order" in page
    assert "Revenue, last 14 days" in page
    assert "Question" in page

    messages = admin_client.get("/admin/messages").get_data(as_text=True)
    assert "Does the lamp come with a bulb?" in messages
