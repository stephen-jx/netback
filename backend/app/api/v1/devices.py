"""Device API endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db
from app.models import Device, DeviceGroup
from app.schemas import (
    DeviceCreate, DeviceUpdate, DeviceResponse, DeviceBrief, DeviceListResponse
)
from app.services import BackupService

router = APIRouter(prefix="/devices", tags=["devices"])


@router.post("", response_model=DeviceResponse, status_code=201)
async def create_device(
    device_data: DeviceCreate,
    db: AsyncSession = Depends(get_db)
) -> Device:
    """Create a new device."""
    # Check if device with same IP already exists
    stmt = select(Device).where(Device.ip_address == device_data.ip_address)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Device with this IP already exists")
    
    device = Device(**device_data.model_dump())
    db.add(device)
    await db.commit()
    await db.refresh(device)
    return device


@router.get("", response_model=DeviceListResponse)
async def list_devices(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    vendor: Optional[str] = None,
    device_type: Optional[str] = None,
    group_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """List devices with optional filtering."""
    # Build query
    query = select(Device)
    count_query = select(func.count(Device.id))
    
    # Apply filters
    if vendor:
        query = query.where(Device.vendor == vendor)
        count_query = count_query.where(Device.vendor == vendor)
    
    if device_type:
        query = query.where(Device.device_type == device_type)
        count_query = count_query.where(Device.device_type == device_type)
    
    if group_id is not None:
        query = query.where(Device.group_id == group_id)
        count_query = count_query.where(Device.group_id == group_id)
    
    if is_active is not None:
        query = query.where(Device.is_active == is_active)
        count_query = count_query.where(Device.is_active == is_active)
    
    if search:
        search_filter = or_(
            Device.name.ilike(f"%{search}%"),
            Device.ip_address.ilike(f"%{search}%"),
            Device.model.ilike(f"%{search}%"),
            Device.location.ilike(f"%{search}%")
        )
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Get paginated results
    query = query.order_by(Device.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    devices = result.scalars().all()
    
    return {"total": total, "items": devices}


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: int,
    db: AsyncSession = Depends(get_db)
) -> Device:
    """Get device by ID."""
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return device


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    device_data: DeviceUpdate,
    db: AsyncSession = Depends(get_db)
) -> Device:
    """Update a device."""
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Update fields
    update_data = device_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(device, field, value)
    
    await db.commit()
    await db.refresh(device)
    return device


@router.delete("/{device_id}", status_code=204)
async def delete_device(
    device_id: int,
    db: AsyncSession = Depends(get_db)
) -> None:
    """Delete a device."""
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    await db.delete(device)
    await db.commit()


@router.post("/{device_id}/backup", response_model=dict)
async def backup_single_device(
    device_id: int,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Trigger backup for a single device."""
    stmt = select(Device).where(Device.id == device_id, Device.is_active == True)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found or inactive")
    
    backup_service = BackupService(db)
    backup_record = await backup_service.backup_device(device, trigger_type="manual")
    
    return {
        "status": backup_record.status.value,
        "backup_id": backup_record.id,
        "message": "Backup completed successfully" if backup_record.status.value == "success" 
                   else backup_record.error_message
    }


@router.post("/{device_id}/test", response_model=dict)
async def test_device_connection(
    device_id: int,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Test connection to a device."""
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    backup_service = BackupService(db)
    success, message = await backup_service.test_device_connection(device)
    
    return {"success": success, "message": message}


@router.get("/{device_id}/backups", response_model=dict)
async def get_device_backup_history(
    device_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Get backup history for a device."""
    from app.models import BackupRecord
    
    # Check device exists
    stmt = select(Device).where(Device.id == device_id)
    result = await db.execute(stmt)
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Get backup count
    count_stmt = select(func.count(BackupRecord.id)).where(BackupRecord.device_id == device_id)
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    # Get backups
    backup_stmt = (
        select(BackupRecord)
        .where(BackupRecord.device_id == device_id)
        .order_by(BackupRecord.started_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(backup_stmt)
    backups = result.scalars().all()
    
    return {"total": total, "items": backups}