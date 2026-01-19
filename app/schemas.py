"""Pydantic schemas for request/response validation"""
from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field
from app.models import (
    DirectoryGroup, ImportanceTier, AppStatus, 
    Lifecycle, TestResult, UserRole
)


# User Schemas
class UserBase(BaseModel):
    username: str


class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.VIEWER


class UserResponse(UserBase):
    id: int
    role: UserRole
    created_at: datetime
    
    model_config = {"from_attributes": True}


# App Schemas
class AppBase(BaseModel):
    name: str
    importance_tier: ImportanceTier = ImportanceTier.NORMAL
    license_required: bool = False
    license_notes: Optional[str] = None
    kb_link: Optional[str] = None
    notes: Optional[str] = None
    revalidate_every_days: int = 60


class AppCreate(AppBase):
    path: str
    directory_group: DirectoryGroup


class AppUpdate(BaseModel):
    name: Optional[str] = None
    importance_tier: Optional[ImportanceTier] = None
    status: Optional[AppStatus] = None
    lifecycle: Optional[Lifecycle] = None
    license_required: Optional[bool] = None
    license_notes: Optional[str] = None
    kb_link: Optional[str] = None
    notes: Optional[str] = None
    revalidate_every_days: Optional[int] = None
    retired_reason: Optional[str] = None
    retired_detail: Optional[str] = None
    replacement_app_id: Optional[int] = None


class AppResponse(AppBase):
    id: int
    path: str
    directory_group: DirectoryGroup
    status: AppStatus
    lifecycle: Lifecycle
    last_tested_at: Optional[date]
    next_due_at: Optional[date]
    retired_at: Optional[date]
    retired_reason: Optional[str]
    retired_detail: Optional[str]
    replacement_app_id: Optional[int]
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


# TestRun Schemas
class TestRunCreate(BaseModel):
    app_id: int
    result: TestResult
    environment: Optional[str] = None
    detail: str
    evidence: Optional[str] = None
    kb_version: Optional[str] = None


class TestRunResponse(BaseModel):
    id: int
    app_id: int
    tested_at: datetime
    tester: str
    environment: Optional[str]
    result: TestResult
    detail: str
    evidence: Optional[str]
    kb_version: Optional[str]
    
    model_config = {"from_attributes": True}


# Auth Schemas
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    message: str
    username: str
    role: UserRole


# Scan Schemas
class ScanRequest(BaseModel):
    directories: list[DirectoryGroup] = Field(default_factory=lambda: [DirectoryGroup.AESA, DirectoryGroup.PESOS])


class ScanResult(BaseModel):
    created: int = 0
    updated: int = 0
    retired: int = 0
    reactivated: int = 0
    errors: list[str] = Field(default_factory=list)
