"""Backup API endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
import os

from app.core import get_db, settings
from app.models import BackupRecord, Device
from app.schemas import BackupRecordResponse, BackupRecordListResponse, BackupTriggerRequest
from app.services import BackupService

router = APIRouter(prefix="/backups", tags=["backups"])


@router.get("", response_model=BackupRecordListResponse)
async def list_backups(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    device_id: Optional[int] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """List backup records with optional filtering."""
    query = select(BackupRecord)
    count_query = select(func.count(BackupRecord.id))
    
    if device_id:
        query = query.where(BackupRecord.device_id == device_id)
        count_query = count_query.where(BackupRecord.device_id == device_id)
    
    if status:
        query = query.where(BackupRecord.status == status)
        count_query = count_query.where(BackupRecord.status == status)
    
    # Get total
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Get paginated results with device name
    query = (
        query
        .order_by(BackupRecord.started_at.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    backups = result.scalars().all()
    
    # Enrich with device names
    items = []
    for backup in backups:
        item = BackupRecordResponse.model_validate(backup)
        # Get device name
        device_stmt = select(Device.name).where(Device.id == backup.device_id)
        device_result = await db.execute(device_stmt)
        device_name = device_result.scalar_one_or_none()
        item.device_name = device_name
        items.append(item)
    
    return {"total": total, "items": items}


@router.get("/{backup_id}", response_model=BackupRecordResponse)
async def get_backup(
    backup_id: int,
    db: AsyncSession = Depends(get_db)
) -> BackupRecord:
    """Get backup record by ID."""
    stmt = select(BackupRecord).where(BackupRecord.id == backup_id)
    result = await db.execute(stmt)
    backup = result.scalar_one_or_none()
    
    if not backup:
        raise HTTPException(status_code=404, detail="Backup record not found")
    
    return backup


@router.get("/{backup_id}/config")
async def get_backup_config(
    backup_id: int,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Get the actual configuration content of a backup."""
    stmt = select(BackupRecord).where(BackupRecord.id == backup_id)
    result = await db.execute(stmt)
    backup = result.scalar_one_or_none()
    
    if not backup:
        raise HTTPException(status_code=404, detail="Backup record not found")
    
    if not backup.file_path or not os.path.exists(backup.file_path):
        raise HTTPException(status_code=404, detail="Backup file not found")
    
    with open(backup.file_path, 'r', encoding='utf-8') as f:
        config = f.read()
    
    return {
        "backup_id": backup_id,
        "device_id": backup.device_id,
        "config": config,
        "checksum": backup.checksum,
        "file_size": backup.file_size
    }


@router.post("/trigger", response_model=dict)
async def trigger_backup(
    request: BackupTriggerRequest,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Trigger backup for multiple devices."""
    backup_service = BackupService(db)
    
    results = await backup_service.backup_multiple_devices(
        device_ids=request.device_ids,
        trigger_type=request.trigger_type
    )
    
    success_count = sum(1 for r in results if r.status.value == "success")
    failed_count = len(results) - success_count
    
    return {
        "total": len(results),
        "success": success_count,
        "failed": failed_count,
        "backup_ids": [r.id for r in results]
    }


@router.get("/compare/{backup_id1}/{backup_id2}")
async def compare_backups(
    backup_id1: int,
    backup_id2: int,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Compare two backup configurations."""
    # Get both backups
    stmt = select(BackupRecord).where(BackupRecord.id == backup_id1)
    result = await db.execute(stmt)
    backup1 = result.scalar_one_or_none()
    
    stmt = select(BackupRecord).where(BackupRecord.id == backup_id2)
    result = await db.execute(stmt)
    backup2 = result.scalar_one_or_none()
    
    if not backup1 or not backup2:
        raise HTTPException(status_code=404, detail="One or both backup records not found")
    
    if backup1.device_id != backup2.device_id:
        raise HTTPException(status_code=400, detail="Cannot compare backups from different devices")
    
    if not backup1.file_path or not backup2.file_path:
        raise HTTPException(status_code=400, detail="One or both backups have no file")
    
    # Read configs
    with open(backup1.file_path, 'r') as f:
        config1 = f.read()
    with open(backup2.file_path, 'r') as f:
        config2 = f.read()
    
    # Generate diff
    from diff_match_patch import diff_match_patch
    dmp = diff_match_patch()
    diffs = dmp.diff_main(config1, config2)
    dmp.diff_cleanupSemantic(diffs)
    
    diff_html = dmp.diff_prettyHtml(diffs)
    
    # Get device name
    device_stmt = select(Device).where(Device.id == backup1.device_id)
    device_result = await db.execute(device_stmt)
    device = device_result.scalar_one_or_none()
    
    return {
        "device_id": backup1.device_id,
        "device_name": device.name if device else None,
        "backup1_id": backup_id1,
        "backup2_id": backup_id2,
        "diff": diff_html,
        "has_changes": len(diffs) > 1 or any(d[0] != 0 for d in diffs)
    }