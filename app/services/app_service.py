"""App service - business logic for app management"""
from datetime import date, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from app.models import App, TestRun, TestResult, AppStatus, AuditLog


def update_app_after_test(
    db: Session,
    app: App,
    test_result: TestResult,
    actor: str
) -> None:
    """
    Update app status and due date after a test run.
    
    Business rules:
    - Set status based on test result (OK->OK, FAIL->FAIL, Blocked->Blocked)
    - Set last_tested_at to today
    - Calculate next_due_at as today + revalidate_every_days
    """
    today = date.today()
    
    # Map test result to app status
    status_mapping = {
        TestResult.OK: AppStatus.OK,
        TestResult.FAIL: AppStatus.FAIL,
        TestResult.BLOCKED: AppStatus.BLOCKED
    }
    
    old_status = app.status
    app.status = status_mapping[test_result]
    app.last_tested_at = today
    app.next_due_at = today + timedelta(days=app.revalidate_every_days)
    
    db.commit()
    
    # Audit log
    log = AuditLog(
        actor=actor,
        action="UPDATE_APP_STATUS",
        entity_type="App",
        entity_id=app.id,
        details=f"Status changed from {old_status.value} to {app.status.value} after test"
    )
    db.add(log)
    db.commit()


def create_test_run(
    db: Session,
    test_run: TestRun,
    actor: str
) -> TestRun:
    """
    Create a test run and update the app accordingly.
    """
    db.add(test_run)
    db.flush()
    
    # Get the app and update it
    app = db.query(App).filter(App.id == test_run.app_id).first()
    if app:
        update_app_after_test(db, app, test_run.result, actor)
    
    # Audit log
    log = AuditLog(
        actor=actor,
        action="CREATE_TEST_RUN",
        entity_type="TestRun",
        entity_id=test_run.id,
        details=f"Test run created for app {app.name if app else test_run.app_id} with result {test_run.result.value}"
    )
    db.add(log)
    db.commit()
    db.refresh(test_run)
    
    return test_run
