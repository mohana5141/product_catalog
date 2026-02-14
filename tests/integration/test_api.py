"""Integration tests for API endpoints with real database."""
import pytest
from fastapi.testclient import TestClient

from tests.conftest import has_postgres


@pytest.mark.skipif(
    not has_postgres(),
    reason="PostgreSQL not available (set TEST_DATABASE_URL)",
)
class TestProductsAPI:
    def test_create_product_returns_201(self, client: TestClient):
        r = client.post(
            "/api/v1/categories",
            json={"name": "Test Cat", "description": "For tests"},
        )
        assert r.status_code == 201
        cat_id = r.json()["id"]

        r = client.post(
            "/api/v1/products",
            json={
                "name": "Integration Product",
                "description": "Created in test",
                "price": "99.99",
                "sku": "INT-SKU-001",
                "category_ids": [cat_id],
            },
        )
        assert r.status_code == 201
        data = r.json()
        assert data["name"] == "Integration Product"
        assert data["sku"] == "INT-SKU-001"
        assert len(data["categories"]) == 1
        assert data["categories"][0]["name"] == "Test Cat"

    def test_get_product_returns_200(self, client: TestClient):
        r = client.post(
            "/api/v1/products",
            json={
                "name": "Get Test",
                "description": "D",
                "price": "10",
                "sku": "INT-SKU-002",
            },
        )
        assert r.status_code == 201
        pid = r.json()["id"]
        r = client.get(f"/api/v1/products/{pid}")
        assert r.status_code == 200
        assert r.json()["name"] == "Get Test"

    def test_get_product_404(self, client: TestClient):
        r = client.get("/api/v1/products/00000000-0000-0000-0000-000000000000")
        assert r.status_code == 404

    def test_list_products_paginated(self, client: TestClient):
        r = client.get("/api/v1/products?skip=0&limit=5")
        assert r.status_code == 200
        data = r.json()
        assert "items" in data
        assert data["skip"] == 0
        assert data["limit"] == 5

    def test_update_product_returns_200(self, client: TestClient):
        r = client.post(
            "/api/v1/products",
            json={
                "name": "Update Me",
                "description": "D",
                "price": "5",
                "sku": "INT-SKU-003",
            },
        )
        assert r.status_code == 201
        pid = r.json()["id"]
        r = client.put(
            f"/api/v1/products/{pid}",
            json={"name": "Updated Name", "price": "15.50"},
        )
        assert r.status_code == 200
        assert r.json()["name"] == "Updated Name"
        assert r.json()["price"] == 15.50

    def test_delete_product_returns_204(self, client: TestClient):
        r = client.post(
            "/api/v1/products",
            json={
                "name": "Delete Me",
                "description": "D",
                "price": "1",
                "sku": "INT-SKU-004",
            },
        )
        assert r.status_code == 201
        pid = r.json()["id"]
        r = client.delete(f"/api/v1/products/{pid}")
        assert r.status_code == 204
        r = client.get(f"/api/v1/products/{pid}")
        assert r.status_code == 404

    def test_search_products(self, client: TestClient):
        r = client.get(
            "/api/v1/products/search",
            params={"q": "mouse", "min_price": 0, "max_price": 100},
        )
        assert r.status_code == 200
        data = r.json()
        assert "items" in data


@pytest.mark.skipif(
    not has_postgres(),
    reason="PostgreSQL not available",
)
class TestCategoriesAPI:
    def test_create_category_201(self, client: TestClient):
        r = client.post(
            "/api/v1/categories",
            json={"name": "API Test Category", "description": "Desc"},
        )
        assert r.status_code == 201
        assert r.json()["name"] == "API Test Category"

    def test_list_categories(self, client: TestClient):
        r = client.get("/api/v1/categories?skip=0&limit=10")
        assert r.status_code == 200
        assert "items" in r.json()

    def test_get_category_404(self, client: TestClient):
        r = client.get("/api/v1/categories/00000000-0000-0000-0000-000000000000")
        assert r.status_code == 404


@pytest.mark.skipif(
    not has_postgres(),
    reason="PostgreSQL not available",
)
def test_health_endpoint(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "UP"}
