"""Scan/Import routes (API)"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import ScanRequest, ScanResult
from app.models import User, DirectoryGroup
from app.dependencies import require_admin
from app.services import scan_service

router = APIRouter(prefix="/api/scan", tags=["scan"])


@router.post("/", response_model=ScanResult)
async def run_scan(
    scan_request: ScanRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Run directory scan and import apps"""
    result = {
        "created": 0,
        "updated": 0,
        "retired": 0,
        "reactivated": 0,
        "errors": []
    }
    
    for directory_group in scan_request.directories:
        try:
            dir_result = scan_service.import_apps_from_scan(
                db,
                directory_group,
                current_user.username
            )
            result["created"] += dir_result["created"]
            result["updated"] += dir_result["updated"]
            result["retired"] += dir_result["retired"]
            result["reactivated"] += dir_result["reactivated"]
            result["errors"].extend(dir_result["errors"])
        except Exception as e:
            result["errors"].append(f"Error scanning {directory_group.value}: {str(e)}")
    
    return result
