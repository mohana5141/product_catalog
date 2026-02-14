"""Category repository - data access for categories."""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session

from src.models import Category
from .base import IRepository


class ICategoryRepository(IRepository[Category]):
    """Interface for category repository."""
    pass


class CategoryRepository(ICategoryRepository):
    """SQLAlchemy implementation of category repository."""

    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, item_id: str) -> Optional[Category]:
        try:
            uid = UUID(item_id)
        except ValueError:
            return None
        return self._session.query(Category).filter(Category.id == uid).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Category]:
        return (
            self._session.query(Category)
            .order_by(Category.name)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def add(self, item: Category) -> Category:
        self._session.add(item)
        self._session.flush()
        self._session.refresh(item)
        return item

    def update(self, item_id: str, item: Category) -> Optional[Category]:
        try:
            uid = UUID(item_id)
        except ValueError:
            return None
        existing = self._session.query(Category).filter(Category.id == uid).first()
        if not existing:
            return None
        existing.name = item.name
        existing.description = item.description
        self._session.flush()
        self._session.refresh(existing)
        return existing

    def delete(self, item_id: str) -> bool:
        try:
            uid = UUID(item_id)
        except ValueError:
            return False
        existing = self._session.query(Category).filter(Category.id == uid).first()
        if not existing:
            return False
        self._session.delete(existing)
        return True

    def get_by_ids(self, ids: List[str]) -> List[Category]:
        """Get multiple categories by IDs (for linking products)."""
        uuids = []
        for i in ids:
            try:
                uuids.append(UUID(i))
            except ValueError:
                continue
        if not uuids:
            return []
        return self._session.query(Category).filter(Category.id.in_(uuids)).all()
