"""Tests for authentication service"""
import pytest
from app.services import auth_service
from app.models import UserRole


def test_hash_password():
    """Test password hashing"""
    password = "testpassword123"
    hashed = auth_service.hash_password(password)
    
    assert hashed != password
    assert auth_service.verify_password(password, hashed)
    assert not auth_service.verify_password("wrongpassword", hashed)


def test_create_user(db_session):
    """Test user creation"""
    user = auth_service.create_user(
        db=db_session,
        username="newuser",
        password="password123",
        role=UserRole.VIEWER
    )
    
    assert user.id is not None
    assert user.username == "newuser"
    assert user.role == UserRole.VIEWER
    assert user.password_hash != "password123"


def test_authenticate_user(db_session, test_user):
    """Test user authentication"""
    # Valid credentials
    user = auth_service.authenticate_user(db_session, "testuser", "testpass")
    assert user is not None
    assert user.username == "testuser"
    
    # Invalid password
    user = auth_service.authenticate_user(db_session, "testuser", "wrongpass")
    assert user is None
    
    # Invalid username
    user = auth_service.authenticate_user(db_session, "nonexistent", "testpass")
    assert user is None


def test_session_token(test_user):
    """Test session token creation and verification"""
    token = auth_service.create_session_token(test_user.username)
    assert token is not None
    
    # Verify valid token
    username = auth_service.verify_session_token(token)
    assert username == test_user.username
    
    # Verify invalid token
    username = auth_service.verify_session_token("invalid_token")
    assert username is None


def test_get_user_by_username(db_session, test_user):
    """Test getting user by username"""
    user = auth_service.get_user_by_username(db_session, "testuser")
    assert user is not None
    assert user.id == test_user.id
    
    user = auth_service.get_user_by_username(db_session, "nonexistent")
    assert user is None


def test_get_user_by_id(db_session, test_user):
    """Test getting user by ID"""
    user = auth_service.get_user_by_id(db_session, test_user.id)
    assert user is not None
    assert user.username == test_user.username
    
    user = auth_service.get_user_by_id(db_session, 99999)
    assert user is None
