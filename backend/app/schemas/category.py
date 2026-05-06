from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CategoryBase(BaseModel):
    """Base schema for category."""
    name: str = Field(..., min_length=1, max_length=100)
    color: str = "#3B82F6"
    icon: Optional[str] = None
    sort_order: int = 0


class CreateCategory(CategoryBase):
    """Schema for creating a category."""
    pass


class UpdateCategory(BaseModel):
    """Schema for updating a category."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    color: Optional[str] = None
    icon: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class CategoryResponse(CategoryBase):
    """Schema for category response."""
    id: int
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True
