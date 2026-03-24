"""Backup record model."""
from datetime import datetime
from sqlalchemy import String, Text, Boolean, DateTime, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional
import enum

from app.core.database import Base


class BackupStatus(str, enum.Enum):
    """Backup status."""
    SUCCESS = "success"
    FAILED = "failed"
    RUNNING = "running"


class BackupRecord(Base):
    """Backup record for storing backup history."""
    __tablename__ = "backup_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[int] = mapped_column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    
    # Backup info
    status: Mapped[BackupStatus] = mapped_column(SQLEnum(BackupStatus), default=BackupStatus.RUNNING, comment="Backup status")
    file_path: Mapped[Optional[str]] = mapped_column(String(500), comment="Backup file path")
    file_size: Mapped[Optional[int]] = mapped_column(Integer, comment="File size in bytes")
    checksum: Mapped[Optional[str]] = mapped_column(String(64), comment="SHA256 checksum")
    
    # Timing
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, comment="Started at")
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="Completed at")
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, comment="Duration in seconds")
    
    # Result
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment="Error message if failed")
    config_diff: Mapped[Optional[str]] = mapped_column(Text, comment="Diff from previous backup")
    has_changes: Mapped[Optional[bool]] = mapped_column(Boolean, comment="Has config changes from previous")
    
    # Trigger
    trigger_type: Mapped[str] = mapped_column(String(50), default="scheduled", comment="scheduled/manual/api")
    triggered_by: Mapped[Optional[str]] = mapped_column(String(255), comment="User who triggered")
    
    # Relationships
    device: Mapped["Device"] = relationship("Device", back_populates="backups")
    
    def __repr__(self) -> str:
        return f"<BackupRecord(id={self.id}, device_id={self.device_id}, status={self.status})>"


# Import here to avoid circular imports
from .device import Device