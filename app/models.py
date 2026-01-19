"""SQLAlchemy ORM Models"""
from datetime import datetime, date
from typing import Optional
from sqlalchemy import (
    Column, Integer, String, Boolean, Text, DateTime, Date, 
    ForeignKey, Enum as SQLEnum
)
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class DirectoryGroup(str, enum.Enum):
    """Directory group enum"""
    AESA = "AESA"
    PESOS = "PESOS"


class ImportanceTier(str, enum.Enum):
    """Importance tier enum"""
    ESSENTIAL = "Essential"
    IMPORTANT = "Important"
    NORMAL = "Normal"


class AppStatus(str, enum.Enum):
    """Application QA status enum"""
    PENDING = "Pending"
    OK = "OK"
    FAIL = "FAIL"
    BLOCKED = "Blocked"


class Lifecycle(str, enum.Enum):
    """Application lifecycle enum"""
    ACTIVE = "Active"
    DEPRECATED = "Deprecated"
    RETIRED = "Retired"
    ARCHIVED = "Archived"


class TestResult(str, enum.Enum):
    """Test run result enum"""
    OK = "OK"
    FAIL = "FAIL"
    BLOCKED = "Blocked"


class UserRole(str, enum.Enum):
    """User role enum"""
    ADMIN = "Admin"
    TESTER = "Tester"
    VIEWER = "Viewer"


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.VIEWER, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class App(Base):
    """Application model"""
    __tablename__ = "apps"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    path = Column(String(500), unique=True, nullable=False, index=True)
    directory_group = Column(SQLEnum(DirectoryGroup), nullable=False, index=True)
    importance_tier = Column(SQLEnum(ImportanceTier), default=ImportanceTier.NORMAL, nullable=False, index=True)
    status = Column(SQLEnum(AppStatus), default=AppStatus.PENDING, nullable=False, index=True)
    lifecycle = Column(SQLEnum(Lifecycle), default=Lifecycle.ACTIVE, nullable=False, index=True)
    
    license_required = Column(Boolean, default=False, nullable=False)
    license_notes = Column(Text, nullable=True)
    kb_link = Column(String(500), nullable=True)
    notes = Column(Text, nullable=True)
    
    last_tested_at = Column(Date, nullable=True, index=True)
    revalidate_every_days = Column(Integer, default=60, nullable=False)
    next_due_at = Column(Date, nullable=True, index=True)
    
    retired_at = Column(Date, nullable=True)
    retired_reason = Column(String(255), nullable=True)
    retired_detail = Column(Text, nullable=True)
    replacement_app_id = Column(Integer, ForeignKey("apps.id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    test_runs = relationship("TestRun", back_populates="app", cascade="all, delete-orphan")
    replacement_app = relationship("App", remote_side=[id], foreign_keys=[replacement_app_id])


class TestRun(Base):
    """Test run model"""
    __tablename__ = "test_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    app_id = Column(Integer, ForeignKey("apps.id"), nullable=False, index=True)
    tested_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    tester = Column(String(100), nullable=False)
    environment = Column(String(255), nullable=True)
    result = Column(SQLEnum(TestResult), nullable=False, index=True)
    detail = Column(Text, nullable=False)
    evidence = Column(String(500), nullable=True)
    kb_version = Column(String(100), nullable=True)
    
    # Relationships
    app = relationship("App", back_populates="test_runs")
    attachments = relationship("TestRunAttachment", back_populates="test_run", cascade="all, delete-orphan")


class AuditLog(Base):
    """Audit log model"""
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String(100), nullable=False, index=True)
    action = Column(String(100), nullable=False, index=True)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class TestRunAttachment(Base):
    """Attachment files for test runs"""
    __tablename__ = "test_run_attachments"
    
    id = Column(Integer, primary_key=True, index=True)
    test_run_id = Column(Integer, ForeignKey("test_runs.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(Integer, nullable=False)
    uploaded_by = Column(String(100), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship
    test_run = relationship("TestRun", back_populates="attachments")


class SavedFilter(Base):
    """Saved search filters"""
    __tablename__ = "saved_filters"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    filter_data = Column(Text, nullable=False)  # JSON
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
