"""Unit of Work - manages transactions and repository access."""
from abc import ABC, abstractmethod
from contextlib import contextmanager
from typing import Generator

from src.database import SessionLocal
from src.repositories import (
    IProductRepository,
    ICategoryRepository,
    ProductRepository,
    CategoryRepository,
)


class IUnitOfWork(ABC):
    """Interface for Unit of Work."""

    @property
    @abstractmethod
    def products(self) -> IProductRepository:
        pass

    @property
    @abstractmethod
    def categories(self) -> ICategoryRepository:
        pass

    @abstractmethod
    def begin(self) -> None:
        pass

    @abstractmethod
    def commit(self) -> None:
        pass

    @abstractmethod
    def rollback(self) -> None:
        pass

    @abstractmethod
    def dispose(self) -> None:
        pass


class SQLUnitOfWork(IUnitOfWork):
    """SQL implementation of Unit of Work using a single shared session."""

    def __init__(self):
        self._session = SessionLocal()
        self._product_repo: IProductRepository = ProductRepository(self._session)
        self._category_repo: ICategoryRepository = CategoryRepository(self._session)

    @property
    def products(self) -> IProductRepository:
        return self._product_repo

    @property
    def categories(self) -> ICategoryRepository:
        return self._category_repo

    def begin(self) -> None:
        pass  # Session starts in implicit transaction

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()

    def dispose(self) -> None:
        self._session.close()


@contextmanager
def unit_of_work() -> Generator[IUnitOfWork, None, None]:
    """Context manager for Unit of Work. Commits on success, rolls back on error."""
    uow = SQLUnitOfWork()
    try:
        uow.begin()
        yield uow
        uow.commit()
    except Exception:
        uow.rollback()
        raise
    finally:
        uow.dispose()
