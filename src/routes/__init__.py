"""API routes."""
from fastapi import APIRouter
from .products import router as products_router
from .categories import router as categories_router
from .health import router as health_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(products_router, prefix="/products", tags=["products"])
api_router.include_router(categories_router, prefix="/categories", tags=["categories"])
api_router.include_router(health_router, tags=["health"])
