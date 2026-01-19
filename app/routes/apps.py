"""App management routes (API)"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Form, UploadFile, File
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.database import get_db
from app.schemas import AppResponse, AppUpdate, TestRunCreate, TestRunResponse
from app.models import User, App, TestRun, AppStatus, Lifecycle, ImportanceTier, DirectoryGroup
from app.dependencies import get_current_user, require_tester_or_admin
from app.services import app_service, due_service
import csv
import io
import openpyxl

router = APIRouter(prefix="/api/apps", tags=["apps"])


@router.get("/", response_model=List[AppResponse])
async def list_apps(
    search: Optional[str] = Query(None),
    status: Optional[AppStatus] = Query(None),
    tier: Optional[ImportanceTier] = Query(None),
    lifecycle: Optional[Lifecycle] = Query(None),
    directory_group: Optional[DirectoryGroup] = Query(None),
    only_due: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List apps with filters"""
    query = db.query(App)
    
    # Apply filters
    if search:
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
        # Get due apps only
        due_apps = due_service.calculate_due_apps(db)
        due_ids = [app.id for app in due_apps]
        query = query.filter(App.id.in_(due_ids))
    
    apps = query.order_by(App.name).all()
    return apps


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_app_form(
    name: str = Form(...),
    directory_group: str = Form(...),
    importance_tier: str = Form(...),
    revalidate_every_days: int = Form(...),
    lifecycle: str = Form(...),
    path: Optional[str] = Form(None),
    notes: Optional[str] = Form(None),
    current_user: User = Depends(require_tester_or_admin),
    db: Session = Depends(get_db)
):
    """Create app from form"""
    # Check if app already exists
    existing = db.query(App).filter(App.name == name).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"App '{name}' already exists")
    
    # Create new app
    app = App(
        name=name,
        directory_group=DirectoryGroup(directory_group),
        importance_tier=ImportanceTier(importance_tier),
        revalidate_every_days=revalidate_every_days,
        lifecycle=Lifecycle(lifecycle),
        path=path or "",
        notes=notes or "",
        status=AppStatus.PENDING
    )
    
    db.add(app)
    db.commit()
    
    return RedirectResponse(url="/apps", status_code=303)


@router.post("/import-csv")
async def import_apps_csv(
    file: UploadFile = File(...),
    current_user: User = Depends(require_tester_or_admin),
    db: Session = Depends(get_db)
):
    """Import apps from CSV or Excel file"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Read file content
    content = await file.read()
    
    # Process based on file type
    if file.filename.endswith('.csv'):
        rows = _parse_csv(content)
    elif file.filename.endswith(('.xlsx', '.xls')):
        rows = _parse_excel(content)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Use CSV or Excel")
    
    # Import apps
    created = 0
    updated = 0
    errors = []
    
    for idx, row in enumerate(rows, start=2):
        try:
            if not row.get('name'):
                continue
            
            # Check if app exists
            app = db.query(App).filter(App.name == row['name']).first()
            
            if app:
                # Update existing
                app.directory_group = DirectoryGroup(row['directory_group'])
                app.importance_tier = ImportanceTier(row['importance_tier'])
                app.revalidate_every_days = int(row['revalidate_every_days'])
                app.lifecycle = Lifecycle(row['lifecycle'])
                updated += 1
            else:
                # Create new
                app = App(
                    name=row['name'],
                    directory_group=DirectoryGroup(row['directory_group']),
                    importance_tier=ImportanceTier(row['importance_tier']),
                    revalidate_every_days=int(row['revalidate_every_days']),
                    lifecycle=Lifecycle(row['lifecycle']),
                    status=AppStatus.PENDING,
                    path=row.get('path', ''),
                    notes=row.get('notes', '')
                )
                db.add(app)
                created += 1
                
        except Exception as e:
            errors.append(f"Row {idx}: {str(e)}")
    
    db.commit()
    
    # Redirect with message
    msg = f"Imported: {created} created, {updated} updated"
    if errors:
        msg += f", {len(errors)} errors"
    
    return RedirectResponse(url=f"/apps?msg={msg}", status_code=303)


def _parse_csv(content: bytes) -> List[dict]:
    """Parse CSV content"""
    text = content.decode('utf-8')
    reader = csv.DictReader(io.StringIO(text))
    return list(reader)


def _parse_excel(content: bytes) -> List[dict]:
    """Parse Excel content"""
    workbook = openpyxl.load_workbook(io.BytesIO(content))
    sheet = workbook.active
    
    # Get headers from first row
    headers = [cell.value for cell in sheet[1]]
    
    # Get data rows
    rows = []
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if any(row):  # Skip empty rows
            rows.append(dict(zip(headers, row)))
    
    return rows


@router.get("/{app_id}", response_model=AppResponse)
async def get_app(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get app by ID"""
    app = db.query(App).filter(App.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    return app


@router.patch("/{app_id}", response_model=AppResponse)
async def update_app(
    app_id: int,
    app_update: AppUpdate,
    current_user: User = Depends(require_tester_or_admin),
    db: Session = Depends(get_db)
):
    """Update app"""
    app = db.query(App).filter(App.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    # Update fields
    update_data = app_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(app, key, value)
    
    db.commit()
    db.refresh(app)
    return app


@router.get("/{app_id}/test-runs", response_model=List[TestRunResponse])
async def list_test_runs(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List test runs for an app"""
    app = db.query(App).filter(App.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    test_runs = db.query(TestRun).filter(
        TestRun.app_id == app_id
    ).order_by(TestRun.tested_at.desc()).all()
    
    return test_runs


@router.post("/{app_id}/test-runs", response_model=TestRunResponse, status_code=status.HTTP_201_CREATED)
async def create_test_run(
    app_id: int,
    test_run_data: TestRunCreate,
    current_user: User = Depends(require_tester_or_admin),
    db: Session = Depends(get_db)
):
    """Create a test run for an app"""
    # Validate app exists
    app = db.query(App).filter(App.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    # Create test run
    test_run = TestRun(
        app_id=app_id,
        tester=current_user.username,
        result=test_run_data.result,
        environment=test_run_data.environment,
        detail=test_run_data.detail,
        evidence=test_run_data.evidence,
        kb_version=test_run_data.kb_version
    )
    
    # Use service to create and update app
    test_run = app_service.create_test_run(db, test_run, current_user.username)
    
    return test_run
