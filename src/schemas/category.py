"""Category API schemas."""
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class CategoryResponse(CategoryBase):
    id: UUID

    class Config:
        from_attributes = True


class CategoryListResponse(BaseModel):
    items: List["CategoryResponse"]
    skip: int
    limit: int
