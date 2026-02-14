"""Generic repository interface (Repository Pattern)."""
from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class IRepository(ABC, Generic[T]):
    """Abstract interface for repository operations."""

    @abstractmethod
    def get_by_id(self, item_id: str) -> Optional[T]:
        """Get a single entity by ID."""
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Get a paginated list of entities."""
        pass

    @abstractmethod
    def add(self, item: T) -> T:
        """Add a new entity."""
        pass

    @abstractmethod
    def update(self, item_id: str, item: T) -> Optional[T]:
        """Update an existing entity by ID."""
        pass

    @abstractmethod
    def delete(self, item_id: str) -> bool:
        """Delete an entity by ID. Returns True if deleted."""
        pass
