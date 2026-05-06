from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.category_service import CategoryService
from app.schemas.category import (
    CreateCategory,
    UpdateCategory,
    CategoryResponse,
)

router = APIRouter(prefix="/api/v1/categories", tags=["categories"])


@router.get("/", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    """List all active categories."""
    service = CategoryService(db)
    categories = service.get_categories(active_only=True)
    return [CategoryResponse.model_validate(cat) for cat in categories]


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Get a single category by ID."""
    service = CategoryService(db)
    category = service.get_category_by_id(category_id)

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return CategoryResponse.model_validate(category)


@router.post("/", response_model=CategoryResponse)
def create_category(category_data: CreateCategory, db: Session = Depends(get_db)):
    """Create a new category."""
    service = CategoryService(db)
    category = service.create_category(category_data.model_dump())
    return CategoryResponse.model_validate(category)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int, category_data: UpdateCategory, db: Session = Depends(get_db)
):
    """Update a category."""
    service = CategoryService(db)
    category = service.update_category(
        category_id, category_data.model_dump(exclude_unset=True)
    )

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return CategoryResponse.model_validate(category)


@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """Delete a category (soft delete - set inactive)."""
    service = CategoryService(db)
    success = service.delete_category(category_id)

    if not success:
        raise HTTPException(status_code=404, detail="Category not found")

    return {"message": "Category deleted successfully"}
