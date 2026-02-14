# Product Catalog Service

A robust backend microservice for an e-commerce platform that manages products and categories. Built with **FastAPI**, **PostgreSQL**, and clean architecture: **Repository Pattern**, **Unit of Work**, and a **Service Layer**.

## Features

- **RESTful API**: Full CRUD for products and categories, with proper HTTP methods and status codes.
- **Repository Pattern**: Data access abstracted behind `IProductRepository` and `ICategoryRepository`.
- **Unit of Work**: Transactional operations (e.g. creating a product and linking categories) are atomic.
- **Advanced Search**: `GET /products/search` with keyword (name/description), category filter, and price range, with pagination.
- **Pydantic Validation**: Request/response validation and consistent error responses.
- **OpenAPI/Swagger**: Auto-generated docs at `/docs` and ReDoc at `/redoc`.
- **Docker**: One-command setup with `docker-compose up`.

## Project Structure

```
.
├── src/
│   ├── main.py              # FastAPI app entry, lifespan, routes
│   ├── config.py            # Settings (env)
│   ├── database.py          # SQLAlchemy engine and session
│   ├── unit_of_work.py      # IUnitOfWork, SQLUnitOfWork
│   ├── dependencies.py      # DI for UoW and services
│   ├── seed.py              # DB seeding (10 products, 3 categories)
│   ├── models/              # SQLAlchemy entities
│   │   ├── product.py
│   │   ├── category.py
│   │   └── product_category.py
│   ├── schemas/             # Pydantic request/response
│   │   ├── product.py
│   │   ├── category.py
│   │   └── common.py
│   ├── repositories/        # Data access (Repository Pattern)
│   │   ├── base.py          # IRepository[T]
│   │   ├── product_repository.py
│   │   └── category_repository.py
│   ├── services/            # Business logic
│   │   ├── product_service.py
│   │   └── category_service.py
│   └── routes/              # API endpoints
│       ├── products.py
│       ├── categories.py
│       └── health.py
├── tests/
│   ├── unit/
│   │   └── test_repositories.py   # Repository tests (mocked DB)
│   ├── integration/
│   │   └── test_api.py            # API tests (real DB)
│   └── conftest.py
├── schema.sql               # Reference DB schema
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## Setup

### Using Docker (recommended)

1. Clone the repo and from the project root run:

   ```bash
   docker-compose up --build
   ```

2. The API will be at **http://localhost:8000**. Docs at **http://localhost:8000/docs**.

3. The database is seeded automatically with 3 categories and 10 products on first startup.

### Local development

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set `DATABASE_URL` to your PostgreSQL instance.

3. Ensure PostgreSQL is running and the database exists. Then:

   ```bash
   uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Endpoints

Base URL: `http://localhost:8000/api/v1`

### Products

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | `/products` | Create product (201). Body: `name`, `description`, `price`, `sku`, optional `category_ids` |
| GET    | `/products` | List products, paginated (default `skip=0`, `limit=10`) |
| GET    | `/products/search` | Advanced search: `q`, `category_id`, `min_price`, `max_price`, `skip`, `limit` |
| GET    | `/products/{id}` | Get one product (404 if not found) |
| PUT    | `/products/{id}` | Update product (404 if not found) |
| DELETE | `/products/{id}` | Delete product (204, 404 if not found) |

### Categories

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | `/categories` | Create category (201) |
| GET    | `/categories` | List categories (paginated) |
| GET    | `/categories/{id}` | Get one category (404 if not found) |
| PUT    | `/categories/{id}` | Update category |
| DELETE | `/categories/{id}` | Delete category (204) |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/health` | Returns `{"status": "UP"}` (200) for Docker/load balancers |

### Example Requests

**Create a product with categories**

```bash
# Create category
curl -X POST http://localhost:8000/api/v1/categories \
  -H "Content-Type: application/json" \
  -d '{"name": "Electronics", "description": "Tech products"}'

# Create product (use category id from above)
curl -X POST http://localhost:8000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Wireless Mouse",
    "description": "Ergonomic mouse",
    "price": 29.99,
    "sku": "SKU-001",
    "category_ids": ["<category-uuid>"]
  }'
```

**Search products**

```bash
curl "http://localhost:8000/api/v1/products/search?q=mouse&min_price=0&max_price=50&skip=0&limit=10"
```

### Example Responses

- **201 Created** – Product/Category creation returns the created resource with `id`, timestamps, and (for products) `categories`.
- **200 OK** – Get one or list/search with `items`, `skip`, `limit`.
- **204 No Content** – Successful delete.
- **400 Bad Request** – Validation error or business rule (e.g. duplicate SKU). Body: `{"detail": "..."}`.
- **404 Not Found** – Resource not found. Body: `{"detail": "Product not found"}`.
- **500 Internal Server Error** – Unhandled error. Body: `{"detail": "Internal server error", "code": "INTERNAL_ERROR"}`.

## Architecture

### Repository Pattern

- All data access goes through **repositories** (`ProductRepository`, `CategoryRepository`) implementing `IRepository[T]`.
- Handlers and services never use SQLAlchemy or raw SQL directly; they use `uow.products` and `uow.categories`.

### Unit of Work

- `IUnitOfWork` exposes `products`, `categories`, `begin`, `commit`, `rollback`, `dispose`.
- `unit_of_work()` context manager provides one UoW per request: commit on success, rollback on exception, then dispose.
- Creating a product and linking it to categories is done in a single transaction.

### Search Strategy

- Search uses the repository’s `search()` method with:
  - **Keyword**: `ILIKE` on `name` and `description` (indexed columns where applicable).
  - **Category**: join to `product_categories` and filter by `category_id`.
  - **Price**: `min_price` / `max_price` with B-tree index on `price`.
- Pagination via `skip` and `limit` in the query.

### Database Schema

- **products**: `id` (UUID), `name`, `description`, `price`, `sku` (unique), `created_at`, `updated_at`.
- **categories**: `id` (UUID), `name` (unique), `description`.
- **product_categories**: `product_id`, `category_id` (composite PK, FKs with CASCADE).

See `schema.sql` for reference.

## Testing

- **Unit tests** (no DB): Repository layer with mocked session.  
  `pytest tests/unit/`
- **Integration tests** (PostgreSQL): Full API with real DB.  
  Set `TEST_DATABASE_URL` (e.g. `postgresql://user:password@localhost:5432/product_catalog_test`), create the test DB, then:  
  `pytest tests/`

Run all tests:

```bash
# Unit only (no PostgreSQL required)
pytest tests/unit/ -v

# All (integration tests need PostgreSQL)
set TEST_DATABASE_URL=postgresql://user:password@localhost:5432/product_catalog_test
pytest tests/ -v
```

## Environment Variables

See `.env.example`. Main variable:

- `DATABASE_URL` – PostgreSQL connection string (e.g. `postgresql://user:password@host:5432/product_catalog`).

## API Documentation

- **Swagger UI**: http://localhost:8000/docs  
- **ReDoc**: http://localhost:8000/redoc  
