"""Unit tests for Repository layer - isolated from database using mocks."""
import uuid
from unittest.mock import MagicMock, Mock

import pytest
from sqlalchemy.orm import Session

from src.models import Product, Category
from src.repositories import ProductRepository, CategoryRepository


@pytest.fixture
def mock_session():
    return MagicMock(spec=Session)


@pytest.fixture
def product_repo(mock_session):
    return ProductRepository(mock_session)


@pytest.fixture
def category_repo(mock_session):
    return CategoryRepository(mock_session)


class TestProductRepository:
    """Unit tests for ProductRepository with mocked session."""

    def test_add_calls_session_add(self, product_repo, mock_session):
        product = Product(
            name="Test Product",
            description="Desc",
            price=10.99,
            sku="SKU-001",
        )
        product.id = uuid.uuid4()
        mock_session.add = Mock()
        mock_session.flush = Mock()
        mock_session.refresh = Mock()

        result = product_repo.add(product)

        mock_session.add.assert_called_once_with(product)
        mock_session.flush.assert_called_once()
        mock_session.refresh.assert_called_once_with(product)
        assert result is product

    def test_get_by_id_queries_with_uuid(self, product_repo, mock_session):
        uid = uuid.uuid4()
        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_filter = MagicMock()
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None

        result = product_repo.get_by_id(str(uid))

        mock_session.query.assert_called_once_with(Product)
        mock_query.filter.assert_called_once()
        assert result is None

    def test_get_by_id_invalid_uuid_returns_none(self, product_repo, mock_session):
        result = product_repo.get_by_id("not-a-uuid")
        assert result is None
        mock_session.query.assert_not_called()

    def test_delete_returns_false_when_not_found(self, product_repo, mock_session):
        mock_query = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None

        result = product_repo.delete(str(uuid.uuid4()))

        assert result is False


class TestCategoryRepository:
    """Unit tests for CategoryRepository with mocked session."""

    def test_add_calls_session_add(self, category_repo, mock_session):
        category = Category(name="Electronics", description="Tech")
        category.id = uuid.uuid4()
        mock_session.add = Mock()
        mock_session.flush = Mock()
        mock_session.refresh = Mock()

        result = category_repo.add(category)

        mock_session.add.assert_called_once_with(category)
        mock_session.flush.assert_called_once()
        assert result is category

    def test_get_by_id_invalid_uuid_returns_none(self, category_repo, mock_session):
        result = category_repo.get_by_id("invalid")
        assert result is None
        mock_session.query.assert_not_called()
