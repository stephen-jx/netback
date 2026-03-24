"""Device group model."""
from datetime import datetime
from sqlalchemy import String, Text, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List

from app.core.database import Base


class DeviceGroup(Base):
    """Device group for organizing devices."""
    __tablename__ = "device_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, comment="Group name")
    description: Mapped[Optional[str]] = mapped_column(Text, comment="Description")
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, comment="Created at")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Updated at")
    
    # Relationships
    devices: Mapped[List["Device"]] = relationship("Device", back_populates="group")
    
    def __repr__(self) -> str:
        return f"<DeviceGroup(id={self.id}, name='{self.name}')>"