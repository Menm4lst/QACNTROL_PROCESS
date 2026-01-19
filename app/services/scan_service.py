"""Directory scanning service"""
import os
from datetime import date, datetime
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session
from app.models import App, DirectoryGroup, AppStatus, Lifecycle, ImportanceTier, AuditLog
from app.config import settings


def get_directory_path(directory_group: DirectoryGroup) -> str:
    """Get the configured path for a directory group"""
    if directory_group == DirectoryGroup.AESA:
        return settings.dir_aesa
    elif directory_group == DirectoryGroup.PESOS:
        return settings.dir_pesos
    else:
        raise ValueError(f"Unknown directory group: {directory_group}")


def scan_directory(directory_path: str) -> List[Tuple[str, str]]:
    """
    Scan a directory and return list of (folder_name, full_path) tuples.
    Only scans first level folders.
    """
    if not directory_path or not os.path.exists(directory_path):
        raise FileNotFoundError(f"Directory not found: {directory_path}")
    
    folders = []
    try:
        for item in os.listdir(directory_path):
            item_path = os.path.join(directory_path, item)
            if os.path.isdir(item_path):
                folders.append((item, item_path))
    except PermissionError:
        raise PermissionError(f"Permission denied accessing: {directory_path}")
    
    return folders


def import_apps_from_scan(
    db: Session, 
    directory_group: DirectoryGroup,
    actor: str = "system"
) -> Dict[str, int]:
    """
    Import apps from a directory scan.
    
    Returns:
        Dict with counts: created, updated, retired, reactivated, errors
    """
    result = {
        "created": 0,
        "updated": 0,
        "retired": 0,
        "reactivated": 0,
        "errors": []
    }
    
    # Get directory path
    try:
        directory_path = get_directory_path(directory_group)
    except ValueError as e:
        result["errors"].append(str(e))
        return result
    
    # Scan directory
    try:
        scanned_folders = scan_directory(directory_path)
    except (FileNotFoundError, PermissionError) as e:
        result["errors"].append(str(e))
        return result
    
    # Get all paths found in scan
    scanned_paths = {full_path for _, full_path in scanned_folders}
    
    # Process each scanned folder
    for folder_name, full_path in scanned_folders:
        # Check if app exists
        existing_app = db.query(App).filter(App.path == full_path).first()
        
        if existing_app:
            # App exists - check if it was retired and needs reactivation
            if existing_app.lifecycle == Lifecycle.RETIRED:
                existing_app.lifecycle = Lifecycle.ACTIVE
                existing_app.retired_at = None
                existing_app.retired_reason = None
                existing_app.retired_detail = None
                result["reactivated"] += 1
                
                # Audit log
                log = AuditLog(
                    actor=actor,
                    action="REACTIVATE_APP",
                    entity_type="App",
                    entity_id=existing_app.id,
                    details=f"Reactivated app '{folder_name}' - found in scan after being retired"
                )
                db.add(log)
            else:
                # Update name if changed
                if existing_app.name != folder_name:
                    existing_app.name = folder_name
                    result["updated"] += 1
        else:
            # New app - create it
            new_app = App(
                name=folder_name,
                path=full_path,
                directory_group=directory_group,
                status=AppStatus.PENDING,
                lifecycle=Lifecycle.ACTIVE,
                importance_tier=ImportanceTier.NORMAL,
                revalidate_every_days=60
            )
            db.add(new_app)
            db.flush()
            result["created"] += 1
            
            # Audit log
            log = AuditLog(
                actor=actor,
                action="CREATE_APP",
                entity_type="App",
                entity_id=new_app.id,
                details=f"Created new app '{folder_name}' from scan"
            )
            db.add(log)
    
    # Check for apps that no longer exist (retire them)
    active_apps = db.query(App).filter(
        App.directory_group == directory_group,
        App.lifecycle.in_([Lifecycle.ACTIVE, Lifecycle.DEPRECATED])
    ).all()
    
    for app in active_apps:
        if app.path not in scanned_paths:
            # App no longer exists in scan - retire it
            app.lifecycle = Lifecycle.RETIRED
            app.retired_at = date.today()
            app.retired_reason = "Removed from repository (scan)"
            app.retired_detail = f"Not found during scan at {datetime.utcnow().isoformat()}"
            result["retired"] += 1
            
            # Audit log
            log = AuditLog(
                actor=actor,
                action="RETIRE_APP",
                entity_type="App",
                entity_id=app.id,
                details=f"Retired app '{app.name}' - not found in scan"
            )
            db.add(log)
    
    db.commit()
    return result


def scan_all_directories(db: Session, actor: str = "system") -> Dict[str, int]:
    """Scan all configured directories"""
    total_result = {
        "created": 0,
        "updated": 0,
        "retired": 0,
        "reactivated": 0,
        "errors": []
    }
    
    for directory_group in [DirectoryGroup.AESA, DirectoryGroup.PESOS]:
        result = import_apps_from_scan(db, directory_group, actor)
        total_result["created"] += result["created"]
        total_result["updated"] += result["updated"]
        total_result["retired"] += result["retired"]
        total_result["reactivated"] += result["reactivated"]
        total_result["errors"].extend(result["errors"])
    
    return total_result
