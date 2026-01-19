"""Due date calculation service"""
from datetime import date, timedelta
from typing import List
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models import App, AppStatus, Lifecycle


def calculate_due_apps(db: Session) -> List[App]:
    """
    Calculate apps that are due for revalidation.
    
    Rules:
    - Lifecycle must be Active or Deprecated
    - Either status = Pending OR next_due_at <= today
    """
    today = date.today()
    
    query = db.query(App).filter(
        App.lifecycle.in_([Lifecycle.ACTIVE, Lifecycle.DEPRECATED]),
        or_(
            App.status == AppStatus.PENDING,
            App.next_due_at <= today
        )
    ).order_by(
        # Order by importance tier (Essential first, then Important, then Normal)
        App.importance_tier,
        App.next_due_at.asc().nullsfirst()
    )
    
    return query.all()


def get_days_overdue(app: App) -> int:
    """Calculate days overdue for an app"""
    if app.next_due_at is None:
        return 0
    
    today = date.today()
    if app.next_due_at > today:
        return 0
    
    delta = today - app.next_due_at
    return delta.days


def is_app_due(app: App) -> bool:
    """Check if an app is due for revalidation"""
    if app.lifecycle not in [Lifecycle.ACTIVE, Lifecycle.DEPRECATED]:
        return False
    
    if app.status == AppStatus.PENDING:
        return True
    
    if app.next_due_at is None:
        return False
    
    return app.next_due_at <= date.today()
