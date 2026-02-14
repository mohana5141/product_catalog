"""FastAPI dependency injection."""
from typing import Generator

from src.unit_of_work import IUnitOfWork, unit_of_work
from src.services import ProductService, CategoryService


def get_uow() -> Generator[IUnitOfWork, None, None]:
    """Yield a Unit of Work instance per request (transaction scope)."""
    with unit_of_work() as uow:
        yield uow


def get_product_service(uow: IUnitOfWork) -> ProductService:
    return ProductService(uow)


def get_category_service(uow: IUnitOfWork) -> CategoryService:
    return CategoryService(uow)
