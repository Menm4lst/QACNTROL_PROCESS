"""Tests for app service"""
import pytest
from datetime import date, timedelta
from app.services import app_service
from app.models import TestRun, TestResult, AppStatus


def test_update_app_after_test_ok(db_session, test_app):
    """Test updating app after OK test result"""
    app_service.update_app_after_test(
        db=db_session,
        app=test_app,
        test_result=TestResult.OK,
        actor="testuser"
    )
    
    assert test_app.status == AppStatus.OK
    assert test_app.last_tested_at == date.today()
    assert test_app.next_due_at == date.today() + timedelta(days=60)


def test_update_app_after_test_fail(db_session, test_app):
    """Test updating app after FAIL test result"""
    app_service.update_app_after_test(
        db=db_session,
        app=test_app,
        test_result=TestResult.FAIL,
        actor="testuser"
    )
    
    assert test_app.status == AppStatus.FAIL
    assert test_app.last_tested_at == date.today()
    assert test_app.next_due_at == date.today() + timedelta(days=60)


def test_update_app_after_test_blocked(db_session, test_app):
    """Test updating app after Blocked test result"""
    app_service.update_app_after_test(
        db=db_session,
        app=test_app,
        test_result=TestResult.BLOCKED,
        actor="testuser"
    )
    
    assert test_app.status == AppStatus.BLOCKED
    assert test_app.last_tested_at == date.today()
    assert test_app.next_due_at == date.today() + timedelta(days=60)


def test_create_test_run(db_session, test_app):
    """Test creating a test run"""
    test_run = TestRun(
        app_id=test_app.id,
        tester="testuser",
        result=TestResult.OK,
        detail="Test passed successfully",
        environment="Production"
    )
    
    created_run = app_service.create_test_run(
        db=db_session,
        test_run=test_run,
        actor="testuser"
    )
    
    assert created_run.id is not None
    assert created_run.app_id == test_app.id
    assert created_run.result == TestResult.OK
    
    # Verify app was updated
    db_session.refresh(test_app)
    assert test_app.status == AppStatus.OK
    assert test_app.last_tested_at == date.today()


def test_create_test_run_updates_due_date_with_custom_interval(db_session, test_app):
    """Test that test run respects custom revalidation interval"""
    test_app.revalidate_every_days = 30
    db_session.commit()
    
    test_run = TestRun(
        app_id=test_app.id,
        tester="testuser",
        result=TestResult.OK,
        detail="Test passed"
    )
    
    app_service.create_test_run(db=db_session, test_run=test_run, actor="testuser")
    
    db_session.refresh(test_app)
    expected_due = date.today() + timedelta(days=30)
    assert test_app.next_due_at == expected_due
