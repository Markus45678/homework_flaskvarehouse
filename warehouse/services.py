from datetime import date, timedelta
from decimal import Decimal
import random

from .models import Product

PRODUCTS = (
    ("Молоко 2.5%", "Молочні продукти", 900, 349, 529),
    ("Сир Гауда", "Молочні продукти", 250, 899, 1499),
    ("Шоколад молочний", "Солодощі", 100, 299, 799),
    ("Рис басматі", "Крупи", 1000, 649, 1199),
    ("Яблука", "Фрукти", 1000, 399, 899),
    ("Йогурт натуральний", "Молочні продукти", 300, 259, 499),
    ("Макарони твердих сортів", "Бакалія", 500, 329, 749),
    ("Мед квітковий", "Бакалія", 400, 799, 1599),
    ("Печиво вівсяне", "Солодощі", 300, 279, 599),
    ("Кава мелена", "Напої", 250, 899, 1899),
)


def generate_product() -> Product:
    name, category, weight_grams, min_cents, max_cents = random.choice(PRODUCTS)
    price = (Decimal(random.randint(min_cents, max_cents)) / Decimal(100)).quantize(
        Decimal("0.01")
    )
    return Product(
        name=name,
        category=category,
        weight_grams=weight_grams,
        expiry_date=date.today() + timedelta(days=random.randint(14, 365)),
        price=price,
    )
