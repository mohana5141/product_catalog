"""Database seeding - run on startup to populate sample data."""
from decimal import Decimal

from src.unit_of_work import unit_of_work
from src.models import Product, Category
from src.database import get_db_session


def run_seed():
    """Seed categories and products if tables are empty."""
    session = get_db_session()
    try:
        existing = session.query(Category).first()
        if existing:
            session.close()
            return  # Already seeded
    except Exception:
        session.rollback()
        session.close()
        return
    session.close()

    with unit_of_work() as uow:
        c1 = Category(name="Electronics", description="Electronic devices and gadgets")
        c2 = Category(name="Clothing", description="Apparel and fashion")
        c3 = Category(name="Home & Garden", description="Home and garden products")
        uow.categories.add(c1)
        uow.categories.add(c2)
        uow.categories.add(c3)
        # Don't commit yet - same transaction for products

        products_data = [
            ("Wireless Mouse", "Ergonomic wireless mouse with long battery life", "29.99", "SKU-MOUSE-001", [c1]),
            ("USB-C Hub", "7-in-1 USB-C hub with HDMI", "49.99", "SKU-HUB-001", [c1]),
            ("Mechanical Keyboard", "RGB mechanical keyboard", "89.99", "SKU-KBD-001", [c1]),
            ("Cotton T-Shirt", "Organic cotton t-shirt", "24.99", "SKU-SHIRT-001", [c2]),
            ("Denim Jeans", "Slim fit denim jeans", "59.99", "SKU-JEANS-001", [c2]),
            ("Winter Jacket", "Water-resistant winter jacket", "129.99", "SKU-JACKET-001", [c2]),
            ("Garden Hose", "50ft expandable garden hose", "39.99", "SKU-HOSE-001", [c3]),
            ("LED Desk Lamp", "Adjustable LED desk lamp", "34.99", "SKU-LAMP-001", [c3]),
            ("Storage Baskets", "Set of 3 woven storage baskets", "19.99", "SKU-BASKET-001", [c3]),
            ("Smart Watch", "Fitness tracking smartwatch", "199.99", "SKU-WATCH-001", [c1, c2]),
        ]
        for name, desc, price, sku, categories in products_data:
            p = Product(name=name, description=desc, price=Decimal(price), sku=sku, categories=categories)
            uow.products.add(p)
        # commit at end of context manager
    # uow context manager commits here
