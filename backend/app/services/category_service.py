from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.category import Category
from app.utils.logger import logger


class CategoryService:
    """Service for category operations."""

    def __init__(self, db: Session):
        self.db = db

    def create_category(self, category_data: dict) -> Category:
        """Create a new category."""
        try:
            category = Category(
                name=category_data["name"],
                color=category_data.get("color", "#3B82F6"),
                icon=category_data.get("icon"),
                sort_order=category_data.get("sort_order", 0),
                is_active=True,
            )

            self.db.add(category)
            self.db.commit()
            self.db.refresh(category)

            logger.info(f"Category created: {category.id} - {category.name}")
            return category

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create category: {e}")
            raise

    def get_categories(self, active_only: bool = True) -> List[Category]:
        """Get all categories."""
        try:
            query = self.db.query(Category)
            if active_only:
                query = query.filter(Category.is_active == True)

            categories = query.order_by(Category.sort_order.asc()).all()
            return categories

        except Exception as e:
            logger.error(f"Failed to get categories: {e}")
            raise

    def get_category_by_id(self, category_id: int) -> Optional[Category]:
        """Get a single category by ID."""
        try:
            category = (
                self.db.query(Category).filter(Category.id == category_id).first()
            )
            return category
        except Exception as e:
            logger.error(f"Failed to get category {category_id}: {e}")
            raise

    def update_category(
        self, category_id: int, update_data: dict
    ) -> Optional[Category]:
        """Update a category."""
        try:
            category = self.get_category_by_id(category_id)
            if not category:
                return None

            for key, value in update_data.items():
                if value is not None and hasattr(category, key):
                    setattr(category, key, value)

            self.db.commit()
            self.db.refresh(category)

            logger.info(f"Category updated: {category_id}")
            return category

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update category {category_id}: {e}")
            raise

    def delete_category(self, category_id: int) -> bool:
        """Soft delete a category (set inactive)."""
        try:
            category = self.get_category_by_id(category_id)
            if not category:
                return False

            category.is_active = False
            self.db.commit()

            logger.info(f"Category deactivated: {category_id}")
            return True

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete category {category_id}: {e}")
            raise
