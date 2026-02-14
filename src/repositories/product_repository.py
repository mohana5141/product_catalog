"""Product repository - data access for products."""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from src.models import Product
from .base import IRepository


class IProductRepository(IRepository[Product]):
    """Interface for product repository (extends generic IRepository)."""
    pass


class ProductRepository(IProductRepository):
    """SQLAlchemy implementation of product repository."""

    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, item_id: str) -> Optional[Product]:
        try:
            uid = UUID(item_id)
        except ValueError:
            return None
        return self._session.query(Product).filter(Product.id == uid).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Product]:
        return (
            self._session.query(Product)
            .order_by(Product.updated_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def add(self, item: Product) -> Product:
        self._session.add(item)
        self._session.flush()
        self._session.refresh(item)
        return item

    def update(self, item_id: str, item: Product) -> Optional[Product]:
        try:
            uid = UUID(item_id)
        except ValueError:
            return None
        existing = self._session.query(Product).filter(Product.id == uid).first()
        if not existing:
            return None
        existing.name = item.name
        existing.description = item.description
        existing.price = item.price
        existing.sku = item.sku
        if item.categories is not None:
            existing.categories = item.categories
        self._session.flush()
        self._session.refresh(existing)
        return existing

    def delete(self, item_id: str) -> bool:
        try:
            uid = UUID(item_id)
        except ValueError:
            return False
        existing = self._session.query(Product).filter(Product.id == uid).first()
        if not existing:
            return False
        self._session.delete(existing)
        return True

    def search(
        self,
        keyword: Optional[str] = None,
        category_id: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Product]:
        """Advanced search with keyword, category filter, and price range."""
        q = self._session.query(Product).distinct()
        if keyword and keyword.strip():
            term = f"%{keyword.strip()}%"
            q = q.filter(
                or_(
                    Product.name.ilike(term),
                    Product.description.ilike(term),
                )
            )
        if category_id:
            try:
                cid = UUID(category_id)
                q = q.join(Product.categories).filter(Product.categories.any(id=cid))
            except ValueError:
                pass
        if min_price is not None:
            q = q.filter(Product.price >= min_price)
        if max_price is not None:
            q = q.filter(Product.price <= max_price)
        return q.order_by(Product.updated_at.desc()).offset(skip).limit(limit).all()

    def exists_by_sku(self, sku: str, exclude_id: Optional[str] = None) -> bool:
        """Check if a product with given SKU exists (optionally excluding an id)."""
        q = self._session.query(Product.id).filter(Product.sku == sku)
        if exclude_id:
            try:
                q = q.filter(Product.id != UUID(exclude_id))
            except ValueError:
                pass
        return q.first() is not None
