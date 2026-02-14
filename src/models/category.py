"""Category database model."""
import uuid
from sqlalchemy import Column, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)

    products = relationship(
        "Product",
        secondary="product_categories",
        back_populates="categories",
        lazy="selectin",
    )

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"
