"""Web UI routes (Jinja2 templates)"""
from fastapi import APIRouter, Request, Depends, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.database import get_db
from app.models import User, App, AppStatus, Lifecycle, DirectoryGroup, ImportanceTier
from app.dependencies import get_current_user
from app.services import due_service
import csv
from io import StringIO

router = APIRouter(tags=["web"])


def get_current_user_optional(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    """Get current user if logged in, otherwise None"""
    session_token = request.cookies.get("session_token")
    if not session_token:
        return None
    
    from app.services import auth_service
    username = auth_service.verify_session_token(session_token)
    if not username:
        return None
    
    return auth_service.get_user_by_username(db, username)


@router.get("/", response_class=HTMLResponse)
async def index(request: Request, db: Session = Depends(get_db)):
    """Dashboard page"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    # Get statistics
    total_apps = db.query(func.count(App.id)).scalar()
    due_apps = due_service.calculate_due_apps(db)
    due_count = len(due_apps)
    
    pending_count = db.query(func.count(App.id)).filter(App.status == AppStatus.PENDING).scalar()
    ok_count = db.query(func.count(App.id)).filter(App.status == AppStatus.OK).scalar()
    fail_count = db.query(func.count(App.id)).filter(App.status == AppStatus.FAIL).scalar()
    blocked_count = db.query(func.count(App.id)).filter(App.status == AppStatus.BLOCKED).scalar()
    retired_count = db.query(func.count(App.id)).filter(App.lifecycle == Lifecycle.RETIRED).scalar()
    
    # Add overdue days to due apps
    for app in due_apps:
        app.days_overdue = due_service.get_days_overdue(app)
    
    return request.app.state.templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "total_apps": total_apps,
            "due_count": due_count,
            "pending_count": pending_count,
            "ok_count": ok_count,
            "fail_count": fail_count,
            "blocked_count": blocked_count,
            "retired_count": retired_count,
            "due_apps": due_apps[:20]  # Show top 20
        }
    )


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page"""
    return request.app.state.templates.TemplateResponse("login.html", {"request": request})


@router.get("/apps", response_class=HTMLResponse)
async def apps_list(
    request: Request,
    search: Optional[str] = None,
    status: Optional[str] = None,
    tier: Optional[str] = None,
    lifecycle: Optional[str] = None,
    directory_group: Optional[str] = None,
    only_due: bool = False,
    db: Session = Depends(get_db)
):
    """Apps list page"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    query = db.query(App)
    
    # Apply filters
    if search:
        from sqlalchemy import or_
        query = query.filter(
            or_(
                App.name.ilike(f"%{search}%"),
                App.path.ilike(f"%{search}%")
            )
        )
    
    if status:
        query = query.filter(App.status == status)
    
    if tier:
        query = query.filter(App.importance_tier == tier)
    
    if lifecycle:
        query = query.filter(App.lifecycle == lifecycle)
    
    if directory_group:
        query = query.filter(App.directory_group == directory_group)
    
    if only_due:
        due_apps = due_service.calculate_due_apps(db)
        due_ids = [app.id for app in due_apps]
        query = query.filter(App.id.in_(due_ids))
    
    apps = query.order_by(App.name).all()
    
    # Add overdue days
    for app in apps:
        app.days_overdue = due_service.get_days_overdue(app)
        app.is_due = due_service.is_app_due(app)
    
    return request.app.state.templates.TemplateResponse(
        "apps_list.html",
        {
            "request": request,
            "user": user,
            "apps": apps,
            "search": search or "",
            "selected_status": status or "",
            "selected_tier": tier or "",
            "selected_lifecycle": lifecycle or "",
            "selected_directory": directory_group or "",
            "only_due": only_due,
            "statuses": [s.value for s in AppStatus],
            "tiers": [t.value for t in ImportanceTier],
            "lifecycles": [l.value for l in Lifecycle],
            "directories": [d.value for d in DirectoryGroup]
        }
    )


@router.get("/apps/new", response_class=HTMLResponse)
async def app_new_form(request: Request, db: Session = Depends(get_db)):
    """New app form page"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    return request.app.state.templates.TemplateResponse(
        "app_form.html",
        {
            "request": request,
            "user": user,
            "app": None
        }
    )


@router.get("/apps/{app_id}", response_class=HTMLResponse)
async def app_detail(request: Request, app_id: int, db: Session = Depends(get_db)):
    """App detail page"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    app = db.query(App).filter(App.id == app_id).first()
    if not app:
        return RedirectResponse(url="/apps", status_code=302)
    
    app.days_overdue = due_service.get_days_overdue(app)
    app.is_due = due_service.is_app_due(app)
    
    # Get test runs
    from app.models import TestRun
    test_runs = db.query(TestRun).filter(
        TestRun.app_id == app_id
    ).order_by(TestRun.tested_at.desc()).all()
    
    return request.app.state.templates.TemplateResponse(
        "app_detail.html",
        {
            "request": request,
            "user": user,
            "app": app,
            "test_runs": test_runs,
            "statuses": [s.value for s in AppStatus],
            "tiers": [t.value for t in ImportanceTier],
            "lifecycles": [l.value for l in Lifecycle]
        }
    )


@router.get("/scan", response_class=HTMLResponse)
async def scan_page(request: Request, db: Session = Depends(get_db)):
    """Scan/Import page"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    from app.models import UserRole
    if user.role != UserRole.ADMIN:
        return RedirectResponse(url="/", status_code=302)
    
    return request.app.state.templates.TemplateResponse(
        "scan.html",
        {
            "request": request,
            "user": user,
            "directories": [d.value for d in DirectoryGroup]
        }
    )


@router.get("/users", response_class=HTMLResponse)
async def users_page(request: Request, db: Session = Depends(get_db)):
    """Users management page"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    from app.models import UserRole
    if user.role != UserRole.ADMIN:
        return RedirectResponse(url="/", status_code=302)
    
    users = db.query(User).order_by(User.username).all()
    
    return request.app.state.templates.TemplateResponse(
        "users.html",
        {
            "request": request,
            "user": user,
            "users": users,
            "roles": [r.value for r in UserRole]
        }
    )


@router.get("/export/apps", response_class=Response)
async def export_apps(request: Request, db: Session = Depends(get_db)):
    """Export apps to CSV"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    apps = db.query(App).order_by(App.name).all()
    
    # Create CSV
    output = StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "ID", "Name", "Path", "Directory", "Tier", "Status", "Lifecycle",
        "Last Tested", "Next Due", "Days Overdue", "License Required",
        "Notes", "Created At"
    ])
    
    # Data
    for app in apps:
        days_overdue = due_service.get_days_overdue(app)
        writer.writerow([
            app.id,
            app.name,
            app.path,
            app.directory_group.value,
            app.importance_tier.value,
            app.status.value,
            app.lifecycle.value,
            app.last_tested_at.isoformat() if app.last_tested_at else "",
            app.next_due_at.isoformat() if app.next_due_at else "",
            days_overdue,
            "Yes" if app.license_required else "No",
            app.notes or "",
            app.created_at.isoformat()
        ])
    
    csv_content = output.getvalue()
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=apps_export.csv"}
    )


@router.get("/export/due", response_class=Response)
async def export_due(request: Request, db: Session = Depends(get_db)):
    """Export due apps to CSV"""
    user = get_current_user_optional(request, db)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    
    due_apps = due_service.calculate_due_apps(db)
    
    # Create CSV
    output = StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "ID", "Name", "Path", "Directory", "Tier", "Status",
        "Last Tested", "Next Due", "Days Overdue"
    ])
    
    # Data
    for app in due_apps:
        days_overdue = due_service.get_days_overdue(app)
        writer.writerow([
            app.id,
            app.name,
            app.path,
            app.directory_group.value,
            app.importance_tier.value,
            app.status.value,
            app.last_tested_at.isoformat() if app.last_tested_at else "",
            app.next_due_at.isoformat() if app.next_due_at else "",
            days_overdue
        ])
    
    csv_content = output.getvalue()
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=due_apps_export.csv"}
    )


