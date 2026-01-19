"""File attachment service"""
import os
import uuid
import aiofiles
from datetime import datetime
from typing import List
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models import TestRunAttachment, TestRun


UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt', '.zip', '.rar'}


async def save_attachment(
    db: Session,
    test_run_id: int,
    file: UploadFile,
    uploaded_by: str
) -> TestRunAttachment:
    """Save an uploaded file as attachment"""
    # Verify test run exists
    test_run = db.query(TestRun).filter(TestRun.id == test_run_id).first()
    if not test_run:
        raise ValueError("Test run not found")
    
    # Check file extension
    _, ext = os.path.splitext(file.filename)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")
    
    # Generate unique filename
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Save file
    file_size = 0
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        file_size = len(content)
        
        # Check file size
        if file_size > MAX_FILE_SIZE:
            raise ValueError(f"File too large. Maximum size: {MAX_FILE_SIZE / (1024*1024)}MB")
        
        await f.write(content)
    
    # Create database record
    attachment = TestRunAttachment(
        test_run_id=test_run_id,
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_type=file.content_type or 'application/octet-stream',
        file_size=file_size,
        uploaded_by=uploaded_by,
        uploaded_at=datetime.now()
    )
    
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    
    return attachment


def delete_attachment(db: Session, attachment_id: int) -> bool:
    """Delete an attachment file and database record"""
    attachment = db.query(TestRunAttachment).filter(TestRunAttachment.id == attachment_id).first()
    if not attachment:
        return False
    
    # Delete physical file
    if os.path.exists(attachment.file_path):
        try:
            os.remove(attachment.file_path)
        except Exception as e:
            print(f"Error deleting file: {e}")
    
    # Delete database record
    db.delete(attachment)
    db.commit()
    
    return True


def get_attachments_for_test_run(db: Session, test_run_id: int) -> List[TestRunAttachment]:
    """Get all attachments for a test run"""
    return db.query(TestRunAttachment).filter(
        TestRunAttachment.test_run_id == test_run_id
    ).order_by(TestRunAttachment.uploaded_at.desc()).all()


def get_attachment_by_id(db: Session, attachment_id: int) -> TestRunAttachment:
    """Get attachment by ID"""
    return db.query(TestRunAttachment).filter(TestRunAttachment.id == attachment_id).first()
