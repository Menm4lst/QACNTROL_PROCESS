"""Tests for due service"""
import pytest
from datetime import date, timedelta
from app.services import due_service
from app.models import App, AppStatus, Lifecycle, DirectoryGroup, ImportanceTier


def test_calculate_due_apps_pending(db_session, test_app):
    """Test that pending apps are considered due"""
    test_app.status = AppStatus.PENDING
    test_app.lifecycle = Lifecycle.ACTIVE
    db_session.commit()
    
    due_apps = due_service.calculate_due_apps(db_session)
    assert len(due_apps) == 1
    assert due_apps[0].id == test_app.id


def test_calculate_due_apps_overdue(db_session, test_app_with_due):
    """Test that apps with next_due_at in the past are considered due"""
    due_apps = due_service.calculate_due_apps(db_session)
    assert len(due_apps) == 1
    assert due_apps[0].id == test_app_with_due.id


def test_calculate_due_apps_not_due(db_session, test_app):
    """Test that apps with future next_due_at are not considered due"""
    test_app.status = AppStatus.OK
    test_app.lifecycle = Lifecycle.ACTIVE
    test_app.next_due_at = date.today() + timedelta(days=30)
    db_session.commit()
    
    due_apps = due_service.calculate_due_apps(db_session)
    assert len(due_apps) == 0


def test_calculate_due_apps_retired_not_included(db_session, test_app):
    """Test that retired apps are not included in due list"""
    test_app.status = AppStatus.PENDING
    test_app.lifecycle = Lifecycle.RETIRED
    db_session.commit()
    
    due_apps = due_service.calculate_due_apps(db_session)
    assert len(due_apps) == 0


def test_get_days_overdue(test_app_with_due):
    """Test calculating days overdue"""
    days_overdue = due_service.get_days_overdue(test_app_with_due)
    assert days_overdue == 10


def test_get_days_overdue_not_overdue(test_app):
    """Test calculating days overdue for non-overdue app"""
    test_app.next_due_at = date.today() + timedelta(days=10)
    days_overdue = due_service.get_days_overdue(test_app)
    assert days_overdue == 0


def test_get_days_overdue_no_due_date(test_app):
    """Test calculating days overdue when no due date is set"""
    test_app.next_due_at = None
    days_overdue = due_service.get_days_overdue(test_app)
    assert days_overdue == 0


def test_is_app_due_pending(test_app):
    """Test is_app_due for pending apps"""
    test_app.status = AppStatus.PENDING
    test_app.lifecycle = Lifecycle.ACTIVE
    assert due_service.is_app_due(test_app) is True


def test_is_app_due_overdue(test_app_with_due):
    """Test is_app_due for overdue apps"""
    assert due_service.is_app_due(test_app_with_due) is True


def test_is_app_due_not_due(test_app):
    """Test is_app_due for non-due apps"""
    test_app.status = AppStatus.OK
    test_app.lifecycle = Lifecycle.ACTIVE
    test_app.next_due_at = date.today() + timedelta(days=30)
    assert due_service.is_app_due(test_app) is False


def test_is_app_due_retired(test_app):
    """Test is_app_due for retired apps"""
    test_app.status = AppStatus.PENDING
    test_app.lifecycle = Lifecycle.RETIRED
    assert due_service.is_app_due(test_app) is False
