"""Category service - business logic for categories."""
from typing import List, Optional

from src.models import Category
from src.schemas import CategoryCreate, CategoryUpdate
from src.unit_of_work import IUnitOfWork


class CategoryService:
    """Orchestrates category operations via Unit of Work."""

    def __init__(self, uow: IUnitOfWork):
        self._uow = uow

    def create(self, data: CategoryCreate) -> Category:
        category = Category(name=data.name, description=data.description)
        self._uow.categories.add(category)
        return category

    def get_by_id(self, category_id: str) -> Optional[Category]:
        return self._uow.categories.get_by_id(category_id)

    def get_all(self, skip: int = 0, limit: int = 10) -> List[Category]:
        return self._uow.categories.get_all(skip=skip, limit=limit)

    def update(self, category_id: str, data: CategoryUpdate) -> Optional[Category]:
        existing = self._uow.categories.get_by_id(category_id)
        if not existing:
            return None
        if data.name is not None:
            existing.name = data.name
        if data.description is not None:
            existing.description = data.description
        return self._uow.categories.update(category_id, existing)

    def delete(self, category_id: str) -> bool:
        return self._uow.categories.delete(category_id)
