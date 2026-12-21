def test_catalogue_lists_every_product(client):
    page = client.get("/products").get_data(as_text=True)
    assert "Halo Headphones" in page
    assert "Terra Mugs" in page
    assert "4 products" in page


def test_search_matches_name_and_description(client):
    page = client.get("/products", query_string={"q": "lamp"}).get_data(as_text=True)
    assert "Lumen Lamp" in page
    assert "Halo Headphones" not in page


def test_category_filter(client):
    page = client.get("/products", query_string={"category": "audio"}).get_data(as_text=True)
    assert "Halo Headphones" in page
    assert "Slate Keyboard" not in page


def test_price_filter(client):
    page = client.get("/products", query_string={"min": "100", "max": "200"}).get_data(as_text=True)
    assert "Slate Keyboard" in page
    assert "Terra Mugs" not in page


def test_sort_by_price(client):
    page = client.get("/products", query_string={"sort": "price-asc"}).get_data(as_text=True)
    assert page.index("Terra Mugs") < page.index("Halo Headphones")


def test_unknown_product_is_404(client):
    assert client.get("/product/no-such-thing").status_code == 404


def test_product_page_shows_stock_and_specs(client):
    page = client.get("/product/lumen-lamp").get_data(as_text=True)
    assert "Only 3 left" in page
    assert "Steel" in page


def test_api_lists_products_with_metadata(client):
    payload = client.get("/api/v1/products").get_json()
    assert payload["meta"]["total"] == 4
    assert len(payload["data"]) == 4
    assert payload["data"][0]["price_cents"] > 0


def test_api_single_product(client):
    payload = client.get("/api/v1/products/slate-keyboard").get_json()
    assert payload["data"]["name"] == "Slate Keyboard"
    assert client.get("/api/v1/products/nope").status_code == 404


def test_api_search_and_category(client):
    payload = client.get("/api/v1/products?q=mug").get_json()
    assert payload["meta"]["total"] == 1
    payload = client.get("/api/v1/products?category=audio").get_json()
    assert payload["meta"]["total"] == 1


def test_health_endpoint(client):
    assert client.get("/api/v1/health").get_json()["status"] == "ok"
