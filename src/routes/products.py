"""Product CRUD and search endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query

from src.dependencies import get_uow
from src.unit_of_work import IUnitOfWork
from src.services import ProductService
from src.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
    ErrorResponse,
)

router = APIRouter()


def _product_to_response(product) -> ProductResponse:
    return ProductResponse.model_validate(product)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=201,
    responses={400: {"model": ErrorResponse, "description": "Bad Request"}},
)
def create_product(
    data: ProductCreate,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Create a new product. Optionally assign category_ids."""
    if uow.products.exists_by_sku(data.sku):
        raise HTTPException(status_code=400, detail="Product with this SKU already exists")
    service = ProductService(uow)
    product = service.create(data)
    return _product_to_response(product)


@router.get(
    "/search",
    response_model=ProductListResponse,
    summary="Advanced product search",
    description="Search by keyword (name/description), category, and price range with pagination.",
)
def search_products(
    q: Optional[str] = Query(None, description="Keyword search (name, description)"),
    category_id: Optional[str] = Query(None, description="Filter by category UUID"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    uow: IUnitOfWork = Depends(get_uow),
):
    """Advanced search: keyword, category filter, price range, pagination."""
    service = ProductService(uow)
    items = service.search(
        keyword=q,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        skip=skip,
        limit=limit,
    )
    return ProductListResponse(
        items=[_product_to_response(p) for p in items],
        skip=skip,
        limit=limit,
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    responses={404: {"model": ErrorResponse, "description": "Not Found"}},
)
def get_product(
    product_id: str,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Get a single product by ID."""
    service = ProductService(uow)
    product = service.get_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _product_to_response(product)


@router.get(
    "",
    response_model=ProductListResponse,
)
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    uow: IUnitOfWork = Depends(get_uow),
):
    """List products with pagination (default limit 10, skip 0)."""
    service = ProductService(uow)
    items = service.get_all(skip=skip, limit=limit)
    return ProductListResponse(
        items=[_product_to_response(p) for p in items],
        skip=skip,
        limit=limit,
    )


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    responses={404: {"model": ErrorResponse, "description": "Not Found"}},
)
def update_product(
    product_id: str,
    data: ProductUpdate,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Update an existing product by ID."""
    service = ProductService(uow)
    if data.sku and uow.products.exists_by_sku(data.sku, exclude_id=product_id):
        raise HTTPException(status_code=400, detail="Product with this SKU already exists")
    product = service.update(product_id, data)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return _product_to_response(product)


@router.delete(
    "/{product_id}",
    status_code=204,
    responses={404: {"model": ErrorResponse, "description": "Not Found"}},
)
def delete_product(
    product_id: str,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Delete a product by ID."""
    service = ProductService(uow)
    if not service.delete(product_id):
        raise HTTPException(status_code=404, detail="Product not found")


