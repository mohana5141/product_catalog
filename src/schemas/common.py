"""Common schemas."""
from typing import Optional
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    detail: str
    code: Optional[str] = None


class SearchParams(BaseModel):
    q: Optional[str] = Field(None, description="Keyword search (name, description)")
    category_id: Optional[str] = Field(None, description="Filter by category UUID")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price")
    skip: int = Field(0, ge=0, description="Pagination offset")
    limit: int = Field(10, ge=1, le=100, description="Page size")
