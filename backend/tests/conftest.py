import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.models.task import Task
from app.models.category import Category
from datetime import datetime, timedelta


@pytest.fixture
def db_session():
    """Create a test database session."""
    engine = create_engine("sqlite:///./test_efficiency.db")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_category(db_session):
    """Create a sample category for testing."""
    category = Category(
        name="Work",
        color="#3B82F6",
        icon="briefcase",
        sort_order=1,
        is_active=True,
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    return category


@pytest.fixture
def sample_task(db_session, sample_category):
    """Create a sample task for testing."""
    task = Task(
        title="Test Task",
        description="This is a test task",
        category_id=sample_category.id,
        is_urgent=True,
        is_important=True,
        status="pending",
        due_date=datetime.utcnow() + timedelta(days=1),
        priority=4,
        version=1,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    return task


@pytest.fixture
def sample_tasks(db_session, sample_category):
    """Create multiple sample tasks for testing."""
    tasks = []
    for i in range(5):
        task = Task(
            title=f"Task {i + 1}",
            description=f"Description for task {i + 1}",
            category_id=sample_category.id,
            is_urgent=i % 2 == 0,
            is_important=(i + 1) % 2 == 0,
            status="pending" if i < 3 else "completed",
            due_date=datetime.utcnow() + timedelta(days=i),
            priority=4 if (i % 2 == 0 and (i + 1) % 2 == 0) else 3 if i % 2 == 0 else 2,
            version=1,
        )
        db_session.add(task)
        tasks.append(task)

    db_session.commit()
    return tasks
