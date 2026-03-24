"""Device database model."""
from datetime import datetime
from sqlalchemy import String, Text, Boolean, DateTime, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
import enum

from app.core.database import Base


class DeviceType(str, enum.Enum):
    """Supported device types."""
    SWITCH = "switch"
    ROUTER = "router"
    FIREWALL = "firewall"
    LOAD_BALANCER = "load_balancer"
    OTHER = "other"


class VendorType(str, enum.Enum):
    """Supported vendors."""
    HUAWEI = "huawei"
    H3C = "h3c"
    FORTINET = "fortinet"
    SANGFOR = "sangfor"  # 深信服
    RUIJIE = "ruijie"
    CISCO = "cisco"
    JUNIPER = "juniper"
    OTHER = "other"


class ConnectionProtocol(str, enum.Enum):
    """Connection protocols."""
    SSH = "ssh"
    TELNET = "telnet"


class Device(Base):
    """Network device model."""
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    # Basic info
    name: Mapped[str] = mapped_column(String(255), nullable=False, comment="Device name")
    ip_address: Mapped[str] = mapped_column(String(45), nullable=False, comment="IP address")
    vendor: Mapped[VendorType] = mapped_column(SQLEnum(VendorType), nullable=False, comment="Vendor")
    device_type: Mapped[DeviceType] = mapped_column(SQLEnum(DeviceType), nullable=False, comment="Device type")
    model: Mapped[Optional[str]] = mapped_column(String(255), comment="Device model")
    serial_number: Mapped[Optional[str]] = mapped_column(String(255), comment="Serial number")
    
    # Connection
    protocol: Mapped[ConnectionProtocol] = mapped_column(
        SQLEnum(ConnectionProtocol), 
        default=ConnectionProtocol.SSH,
        comment="Connection protocol"
    )
    port: Mapped[int] = mapped_column(Integer, default=22, comment="Connection port")
    username: Mapped[str] = mapped_column(String(255), nullable=False, comment="Login username")
    password: Mapped[str] = mapped_column(String(255), nullable=False, comment="Login password")
    enable_password: Mapped[Optional[str]] = mapped_column(String(255), comment="Enable password (for Cisco)")
    
    # Backup settings
    backup_enabled: Mapped[bool] = mapped_column(Boolean, default=True, comment="Enable backup")
    backup_schedule: Mapped[Optional[str]] = mapped_column(String(100), comment="Cron schedule")
    last_backup_at: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="Last backup time")
    last_backup_status: Mapped[Optional[str]] = mapped_column(String(50), comment="Last backup status")
    
    # Group
    group_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("device_groups.id"), comment="Group ID")
    
    # Metadata
    description: Mapped[Optional[str]] = mapped_column(Text, comment="Description")
    location: Mapped[Optional[str]] = mapped_column(String(255), comment="Physical location")
    tags: Mapped[Optional[str]] = mapped_column(String(500), comment="Tags (comma separated)")
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="Is active")
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, comment="Created at")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Updated at")
    
    # Relationships
    group: Mapped[Optional["DeviceGroup"]] = relationship("DeviceGroup", back_populates="devices")
    backups: Mapped[List["BackupRecord"]] = relationship("BackupRecord", back_populates="device", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Device(id={self.id}, name='{self.name}', ip='{self.ip_address}', vendor={self.vendor})>"


# Import here to avoid circular imports
from .backup import BackupRecord
from .group import DeviceGroup