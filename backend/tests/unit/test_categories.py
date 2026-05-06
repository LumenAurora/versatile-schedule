import pytest
from app.services.category_service import CategoryService
from app.models.category import Category


class TestCategoryService:
    """Tests for CategoryService."""

    def test_create_category(self, db_session):
        """Test creating a new category."""
        service = CategoryService(db_session)
        category_data = {
            "name": "Personal",
            "color": "#10B981",
            "icon": "user",
            "sort_order": 1,
        }
        category = service.create_category(category_data)

        assert category.name == "Personal"
        assert category.color == "#10B981"
        assert category.is_active == True

    def test_get_categories(self, db_session):
        """Test getting all active categories."""
        service = CategoryService(db_session)

        # Create test categories
        service.create_category({"name": "Work", "color": "#3B82F6"})
        service.create_category({"name": "Personal", "color": "#10B981"})

        categories = service.get_categories(active_only=True)
        assert len(categories) == 2

    def test_update_category(self, db_session):
        """Test updating a category."""
        service = CategoryService(db_session)
        category = service.create_category({"name": "Original", "color": "#FF0000"})

        updated = service.update_category(category.id, {"name": "Updated"})
        assert updated.name == "Updated"

    def test_delete_category(self, db_session):
        """Test soft deleting a category."""
        service = CategoryService(db_session)
        category = service.create_category({"name": "To Delete"})

        result = service.delete_category(category.id)
        assert result == True

        # Verify it's deactivated
        deactivated = service.get_category_by_id(category.id)
        assert deactivated.is_active == False

    def test_get_inactive_categories_excluded(self, db_session):
        """Test that inactive categories are excluded by default."""
        service = CategoryService(db_session)
        service.create_category({"name": "Active"})
        inactive = service.create_category({"name": "Inactive"})
        service.delete_category(inactive.id)

        categories = service.get_categories(active_only=True)
        assert len(categories) == 1
        assert categories[0].name == "Active"
