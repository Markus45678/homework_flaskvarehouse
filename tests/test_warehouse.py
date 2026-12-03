from datetime import date
from decimal import Decimal

from warehouse.extensions import db
from warehouse.models import Product


def add_product(name="Сир", price="49.90"):
    product = Product(
        name=name,
        category="Молочні продукти",
        weight_grams=250,
        expiry_date=date(2030, 1, 15),
        price=Decimal(price),
    )
    db.session.add(product)
    db.session.commit()
    return product


def test_empty_products_page(client):
    response = client.get("/products")
    assert response.status_code == 200
    assert "Склад порожній" in response.get_data(as_text=True)


def test_products_page_shows_record_and_two_decimal_price(client, app):
    with app.app_context():
        add_product()
    response = client.get("/products")
    body = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Сир" in body
    assert "49.90" in body
    assert "Усього товарів: 1" in body


def test_post_replenish_adds_count_and_redirects(client, app):
    response = client.post("/replenish/5")
    assert response.status_code == 303
    assert response.headers["Location"].endswith("/products")
    with app.app_context():
        assert db.session.query(Product).count() == 5


def test_get_replenish_is_not_allowed_and_does_not_write(client, app):
    response = client.get("/replenish/5")
    assert response.status_code == 405
    with app.app_context():
        assert db.session.query(Product).count() == 0


def test_replenish_limits(client, app):
    assert client.post("/replenish/0").status_code == 400
    assert client.post("/replenish/101").status_code == 400
    assert client.post("/replenish/-1").status_code == 404
    with app.app_context():
        assert db.session.query(Product).count() == 0


def test_product_name_is_html_escaped(client, app):
    with app.app_context():
        add_product("<script>alert(1)</script>")
    body = client.get("/products").get_data(as_text=True)
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in body
    assert "<script>alert(1)</script>" not in body


def test_api_serializes_price_as_string_and_keeps_ukrainian_letters(client, app):
    with app.app_context():
        add_product("Сир")
    response = client.get("/api/products")
    assert response.status_code == 200
    assert response.json[0]["price"] == "49.90"
    assert isinstance(response.json[0]["price"], str)
    assert "Сир" in response.get_data(as_text=True)


def test_api_missing_product_returns_json_404(client):
    response = client.get("/api/products/987654")
    assert response.status_code == 404
    assert response.is_json
    assert "error" in response.json


def test_seed_is_idempotent(client, app):
    runner = app.test_cli_runner()
    first = runner.invoke(args=["warehouse", "seed"])
    second = runner.invoke(args=["warehouse", "seed"])
    assert first.exit_code == 0
    assert second.exit_code == 0
    assert "не порожній" in second.output
    with app.app_context():
        assert db.session.query(Product).count() == 10


def test_seed_reset_replaces_existing_products(client, app):
    runner = app.test_cli_runner()
    runner.invoke(args=["warehouse", "seed"])
    result = runner.invoke(args=["warehouse", "seed", "--reset"])
    assert result.exit_code == 0
    with app.app_context():
        assert db.session.query(Product).count() == 10
