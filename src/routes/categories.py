"""Category CRUD endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query

from src.dependencies import get_uow
from src.unit_of_work import IUnitOfWork
from src.services import CategoryService
from src.schemas import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse,
    ErrorResponse,
)

router = APIRouter()


def _category_to_response(category) -> CategoryResponse:
    return CategoryResponse.model_validate(category)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=201,
    responses={400: {"model": ErrorResponse, "description": "Bad Request"}},
)
def create_category(
    data: CategoryCreate,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Create a new category."""
    service = CategoryService(uow)
    category = service.create(data)
    return _category_to_response(category)


@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    responses={404: {"model": ErrorResponse, "description": "Not Found"}},
)
def get_category(
    category_id: str,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Get a single category by ID."""
    service = CategoryService(uow)
    category = service.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return _category_to_response(category)


@router.get(
    "",
    response_model=CategoryListResponse,
)
def list_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    uow: IUnitOfWork = Depends(get_uow),
):
    """List categories with pagination."""
    service = CategoryService(uow)
    items = service.get_all(skip=skip, limit=limit)
    return CategoryListResponse(
        items=[_category_to_response(c) for c in items],
        skip=skip,
        limit=limit,
    )


@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    responses={404: {"model": ErrorResponse, "description": "Not Found"}},
)
def update_category(
    category_id: str,
    data: CategoryUpdate,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Update a category by ID."""
    service = CategoryService(uow)
    category = service.update(category_id, data)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return _category_to_response(category)


@router.delete(
    "/{category_id}",
    status_code=204,
    responses={404: {"model": ErrorResponse, "description": "Not Found"}},
)
def delete_category(
    category_id: str,
    uow: IUnitOfWork = Depends(get_uow),
):
    """Delete a category by ID."""
    service = CategoryService(uow)
    if not service.delete(category_id):
        raise HTTPException(status_code=404, detail="Category not found")
