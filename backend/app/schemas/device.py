"""Device schemas for API validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, IPvAnyAddress
from enum import Enum


class DeviceType(str, Enum):
    SWITCH = "switch"
    ROUTER = "router"
    FIREWALL = "firewall"
    LOAD_BALANCER = "load_balancer"
    OTHER = "other"


class VendorType(str, Enum):
    HUAWEI = "huawei"
    H3C = "h3c"
    FORTINET = "fortinet"
    SANGFOR = "sangfor"
    RUIJIE = "ruijie"
    CISCO = "cisco"
    JUNIPER = "juniper"
    OTHER = "other"


class ConnectionProtocol(str, Enum):
    SSH = "ssh"
    TELNET = "telnet"


class DeviceBase(BaseModel):
    """Base device schema."""
    name: str = Field(..., min_length=1, max_length=255, description="Device name")
    ip_address: str = Field(..., description="IP address")
    vendor: VendorType = Field(..., description="Vendor")
    device_type: DeviceType = Field(..., description="Device type")
    model: Optional[str] = Field(None, max_length=255, description="Device model")
    serial_number: Optional[str] = Field(None, max_length=255, description="Serial number")
    protocol: ConnectionProtocol = Field(ConnectionProtocol.SSH, description="Connection protocol")
    port: int = Field(22, ge=1, le=65535, description="Connection port")
    username: str = Field(..., min_length=1, max_length=255, description="Login username")
    password: str = Field(..., min_length=1, max_length=255, description="Login password")
    enable_password: Optional[str] = Field(None, max_length=255, description="Enable password")
    backup_enabled: bool = Field(True, description="Enable backup")
    backup_schedule: Optional[str] = Field(None, description="Cron schedule")
    group_id: Optional[int] = Field(None, description="Group ID")
    description: Optional[str] = Field(None, description="Description")
    location: Optional[str] = Field(None, max_length=255, description="Physical location")
    tags: Optional[str] = Field(None, max_length=500, description="Tags (comma separated)")


class DeviceCreate(DeviceBase):
    """Schema for creating a device."""
    pass


class DeviceUpdate(BaseModel):
    """Schema for updating a device."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    ip_address: Optional[str] = None
    vendor: Optional[VendorType] = None
    device_type: Optional[DeviceType] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    protocol: Optional[ConnectionProtocol] = None
    port: Optional[int] = Field(None, ge=1, le=65535)
    username: Optional[str] = None
    password: Optional[str] = None
    enable_password: Optional[str] = None
    backup_enabled: Optional[bool] = None
    backup_schedule: Optional[str] = None
    group_id: Optional[int] = None
    description: Optional[str] = None
    location: Optional[str] = None
    tags: Optional[str] = None
    is_active: Optional[bool] = None


class DeviceResponse(DeviceBase):
    """Schema for device response."""
    id: int
    last_backup_at: Optional[datetime]
    last_backup_status: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DeviceBrief(BaseModel):
    """Brief device info for list views."""
    id: int
    name: str
    ip_address: str
    vendor: VendorType
    device_type: DeviceType
    is_active: bool
    last_backup_at: Optional[datetime]
    last_backup_status: Optional[str]
    
    class Config:
        from_attributes = True


class DeviceListResponse(BaseModel):
    """Paginated device list response."""
    total: int
    items: list[DeviceBrief]