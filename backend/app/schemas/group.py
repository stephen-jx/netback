"""Group schemas for API."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class DeviceGroupBase(BaseModel):
    """Base device group schema."""
    name: str = Field(..., min_length=1, max_length=255, description="Group name")
    description: Optional[str] = Field(None, description="Description")


class DeviceGroupCreate(DeviceGroupBase):
    """Schema for creating a device group."""
    pass


class DeviceGroupUpdate(BaseModel):
    """Schema for updating a device group."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class DeviceGroupResponse(DeviceGroupBase):
    """Schema for device group response."""
    id: int
    device_count: int = 0
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DeviceGroupListResponse(BaseModel):
    """Paginated device group list."""
    total: int
    items: list[DeviceGroupResponse]