"""Attachment routes"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import attachment_service


router = APIRouter()


@router.post("/api/test-runs/{test_run_id}/attachments")
async def upload_attachment(
    test_run_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload attachment for a test run"""
    try:
        # TODO: Get current user from session/JWT
        uploaded_by = "admin"  # Placeholder
        
        attachment = await attachment_service.save_attachment(db, test_run_id, file, uploaded_by)
        
        return {
            "id": attachment.id,
            "filename": attachment.original_filename,
            "file_type": attachment.file_type,
            "file_size": attachment.file_size,
            "uploaded_at": attachment.uploaded_at.isoformat()
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/attachments/{attachment_id}")
def download_attachment(attachment_id: int, db: Session = Depends(get_db)):
    """Download an attachment file"""
    attachment = attachment_service.get_attachment_by_id(db, attachment_id)
    
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")
    
    return FileResponse(
        path=attachment.file_path,
        filename=attachment.original_filename,
        media_type=attachment.file_type
    )


@router.delete("/api/attachments/{attachment_id}")
def delete_attachment(attachment_id: int, db: Session = Depends(get_db)):
    """Delete an attachment"""
    success = attachment_service.delete_attachment(db, attachment_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Attachment not found")
    
    return {"message": "Attachment deleted successfully"}


@router.get("/api/test-runs/{test_run_id}/attachments")
def get_test_run_attachments(test_run_id: int, db: Session = Depends(get_db)):
    """Get all attachments for a test run"""
    attachments = attachment_service.get_attachments_for_test_run(db, test_run_id)
    
    return [{
        "id": att.id,
        "filename": att.original_filename,
        "file_type": att.file_type,
        "file_size": att.file_size,
        "uploaded_by": att.uploaded_by,
        "uploaded_at": att.uploaded_at.isoformat()
    } for att in attachments]
