"""Product service - business logic for products."""
from typing import List, Optional
from decimal import Decimal
from uuid import UUID

from src.models import Product
from src.schemas import ProductCreate, ProductUpdate, ProductResponse
from src.unit_of_work import IUnitOfWork


class ProductService:
    """Orchestrates product operations via Unit of Work."""

    def __init__(self, uow: IUnitOfWork):
        self._uow = uow

    def create(self, data: ProductCreate) -> Product:
        product = Product(
            name=data.name,
            description=data.description,
            price=data.price,
            sku=data.sku,
        )
        if data.category_ids:
            categories = self._uow.categories.get_by_ids([str(i) for i in data.category_ids])
            product.categories = categories
        self._uow.products.add(product)
        return product

    def get_by_id(self, product_id: str) -> Optional[Product]:
        return self._uow.products.get_by_id(product_id)

    def get_all(self, skip: int = 0, limit: int = 10) -> List[Product]:
        return self._uow.products.get_all(skip=skip, limit=limit)

    def update(self, product_id: str, data: ProductUpdate) -> Optional[Product]:
        existing = self._uow.products.get_by_id(product_id)
        if not existing:
            return None
        if data.name is not None:
            existing.name = data.name
        if data.description is not None:
            existing.description = data.description
        if data.price is not None:
            existing.price = data.price
        if data.sku is not None:
            existing.sku = data.sku
        if data.category_ids is not None:
            categories = self._uow.categories.get_by_ids([str(i) for i in data.category_ids])
            existing.categories = categories
        return self._uow.products.update(product_id, existing)

    def delete(self, product_id: str) -> bool:
        return self._uow.products.delete(product_id)

    def search(
        self,
        keyword: Optional[str] = None,
        category_id: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        skip: int = 0,
        limit: int = 10,
    ) -> List[Product]:
        return self._uow.products.search(
            keyword=keyword,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            skip=skip,
            limit=limit,
        )
