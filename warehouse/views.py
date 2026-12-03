import click
from flask import Blueprint, flash, jsonify, redirect, render_template, url_for
from sqlalchemy import func, select

from .extensions import db
from .models import Product
from .services import generate_product

bp = Blueprint("warehouse", __name__)


@bp.get("/products")
def products():
    products_query = select(Product).order_by(Product.id)
    products_list = db.session.scalars(products_query).all()
    total = db.session.scalar(select(func.count(Product.id))) or 0
    return render_template("products.html", products=products_list, total=total)


@bp.post("/replenish/<int:count>")
def replenish(count):
    if not 1 <= count <= 100:
        return "Кількість має бути від 1 до 100", 400
    db.session.add_all([generate_product() for _ in range(count)])
    db.session.commit()
    flash(f"Додано {count} нових записів", "success")
    return redirect(url_for("warehouse.products"), code=303)


@bp.get("/api/products")
def api_products():
    products_list = db.session.scalars(select(Product).order_by(Product.id)).all()
    return jsonify([product_to_dict(product) for product in products_list])


@bp.get("/api/products/<int:product_id>")
def api_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Товар не знайдено"}), 404
    return jsonify(product_to_dict(product))


def product_to_dict(product):
    return {
        "id": product.id,
        "name": product.name,
        "category": product.category,
        "weight_grams": product.weight_grams,
        "expiry_date": product.expiry_date.isoformat(),
        "price": format(product.price, ".2f"),
    }


@bp.cli.command("seed")
@click.option("--reset", is_flag=True, help="Видалити всі товари перед заповненням.")
def seed(reset):
    if reset:
        db.session.execute(db.delete(Product))
        db.session.commit()
    elif db.session.scalar(select(func.count(Product.id))):
        click.echo("Склад не порожній; початкові дані не додано.")
        return

    db.session.add_all([generate_product() for _ in range(10)])
    db.session.commit()
    click.echo("Створено 10 товарів.")
