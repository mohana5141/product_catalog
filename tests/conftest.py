"""Pytest fixtures for unit and integration tests."""
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# Integration tests require PostgreSQL. Set TEST_DATABASE_URL for API tests.
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://user:password@localhost:5432/product_catalog_test",
)


def has_postgres():
    """Return True if we can connect to test database."""
    try:
        e = create_engine(TEST_DATABASE_URL)
        e.connect()
        e.dispose()
        return True
    except Exception:
        return False


@pytest.fixture(scope="function")
def db_engine():
    """Create a test database engine (PostgreSQL). Skipped if not available."""
    if not has_postgres():
        pytest.skip("TEST_DATABASE_URL not set or PostgreSQL not reachable")
    engine = create_engine(TEST_DATABASE_URL)
    from src.models import Base
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(db_engine):
    """Provide a clean database session per test."""
    Session = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = Session()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def client(db_engine):
    """FastAPI TestClient with test database (integration tests)."""
    from src.models import Base
    SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

    def override_get_uow():
        from src.unit_of_work import IUnitOfWork
        from src.repositories import ProductRepository, CategoryRepository
        session = SessionTest()

        class TestUoW(IUnitOfWork):
            @property
            def products(self):
                return ProductRepository(session)

            @property
            def categories(self):
                return CategoryRepository(session)

            def begin(self):
                pass

            def commit(self):
                session.commit()

            def rollback(self):
                session.rollback()

            def dispose(self):
                session.close()

        uow = TestUoW()
        try:
            yield uow
            uow.commit()
        except Exception:
            uow.rollback()
            raise
        finally:
            uow.dispose()

    from src.main import app
    from src.dependencies import get_uow
    app.dependency_overrides[get_uow] = override_get_uow
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
