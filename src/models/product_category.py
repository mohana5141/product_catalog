"""Junction table for Product-Category many-to-many relationship."""
from sqlalchemy import Column, ForeignKey, PrimaryKeyConstraint
from sqlalchemy.dialects.postgresql import UUID

from .base import Base


class ProductCategory(Base):
    __tablename__ = "product_categories"
    __table_args__ = (PrimaryKeyConstraint("product_id", "category_id"),)

    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="CASCADE"), nullable=False)
