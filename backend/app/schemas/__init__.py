"""Schemas package."""
from .device import (
    DeviceType, VendorType, ConnectionProtocol,
    DeviceCreate, DeviceUpdate, DeviceResponse, DeviceBrief, DeviceListResponse
)
from .backup import (
    BackupStatus, BackupRecordResponse, BackupRecordListResponse,
    BackupDiffResponse, BackupTriggerRequest
)
from .group import (
    DeviceGroupCreate, DeviceGroupUpdate, DeviceGroupResponse, DeviceGroupListResponse
)
from .user import (
    UserCreate, UserUpdate, UserResponse, Token, LoginRequest
)

__all__ = [
    # Device
    "DeviceType",
    "VendorType",
    "ConnectionProtocol",
    "DeviceCreate",
    "DeviceUpdate",
    "DeviceResponse",
    "DeviceBrief",
    "DeviceListResponse",
    # Backup
    "BackupStatus",
    "BackupRecordResponse",
    "BackupRecordListResponse",
    "BackupDiffResponse",
    "BackupTriggerRequest",
    # Group
    "DeviceGroupCreate",
    "DeviceGroupUpdate",
    "DeviceGroupResponse",
    "DeviceGroupListResponse",
    # User
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "Token",
    "LoginRequest",
]