"""Test configuration and fixtures"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import User, App, DirectoryGroup, ImportanceTier, AppStatus, Lifecycle, UserRole
from app.services import auth_service
from datetime import date


@pytest.fixture(scope="function")
def db_session():
    """Create a test database session"""
    # Use in-memory SQLite for tests
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    user = auth_service.create_user(
        db=db_session,
        username="testuser",
        password="testpass",
        role=UserRole.TESTER
    )
    return user


@pytest.fixture
def test_app(db_session):
    """Create a test app"""
    app = App(
        name="Test App",
        path="C:\\test\\app",
        directory_group=DirectoryGroup.AESA,
        importance_tier=ImportanceTier.NORMAL,
        status=AppStatus.PENDING,
        lifecycle=Lifecycle.ACTIVE,
        revalidate_every_days=60
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)
    return app


@pytest.fixture
def test_app_with_due(db_session):
    """Create a test app that is due"""
    from datetime import timedelta
    app = App(
        name="Due App",
        path="C:\\test\\due_app",
        directory_group=DirectoryGroup.PESOS,
        importance_tier=ImportanceTier.ESSENTIAL,
        status=AppStatus.OK,
        lifecycle=Lifecycle.ACTIVE,
        last_tested_at=date.today() - timedelta(days=70),
        next_due_at=date.today() - timedelta(days=10),
        revalidate_every_days=60
    )
    db_session.add(app)
    db_session.commit()
    db_session.refresh(app)
    return app
