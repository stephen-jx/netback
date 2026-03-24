"""Backup schemas for API."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class BackupStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    RUNNING = "running"


class BackupRecordBase(BaseModel):
    """Base backup record schema."""
    device_id: int
    status: BackupStatus
    trigger_type: str = "manual"
    triggered_by: Optional[str] = None


class BackupRecordResponse(BaseModel):
    """Schema for backup record response."""
    id: int
    device_id: int
    device_name: Optional[str] = None
    status: BackupStatus
    file_path: Optional[str]
    file_size: Optional[int]
    checksum: Optional[str]
    started_at: datetime
    completed_at: Optional[datetime]
    duration_seconds: Optional[int]
    error_message: Optional[str]
    has_changes: Optional[bool]
    trigger_type: str
    triggered_by: Optional[str]
    
    class Config:
        from_attributes = True


class BackupRecordListResponse(BaseModel):
    """Paginated backup record list."""
    total: int
    items: list[BackupRecordResponse]


class BackupDiffResponse(BaseModel):
    """Backup diff response."""
    device_id: int
    device_name: str
    backup1_id: int
    backup2_id: int
    diff: str
    has_changes: bool


class BackupTriggerRequest(BaseModel):
    """Request to trigger backup."""
    device_ids: list[int] = Field(..., min_length=1, description="Device IDs to backup")
    trigger_type: str = Field("manual", description="Trigger type: manual, scheduled, api")