"""System API endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db, settings
from app.models import Device, BackupRecord, DeviceGroup
from app.services import get_scheduler

router = APIRouter(tags=["system"])


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "healthy"}


@router.get("/stats")
async def get_system_stats(db: AsyncSession = Depends(get_db)) -> dict:
    """Get system statistics."""
    # Device stats
    device_count = await db.execute(select(func.count(Device.id)))
    active_devices = await db.execute(
        select(func.count(Device.id)).where(Device.is_active == True)
    )
    backup_enabled = await db.execute(
        select(func.count(Device.id)).where(Device.backup_enabled == True)
    )
    
    # Backup stats
    total_backups = await db.execute(select(func.count(BackupRecord.id)))
    successful_backups = await db.execute(
        select(func.count(BackupRecord.id)).where(BackupRecord.status == "success")
    )
    failed_backups = await db.execute(
        select(func.count(BackupRecord.id)).where(BackupRecord.status == "failed")
    )
    
    # Group stats
    group_count = await db.execute(select(func.count(DeviceGroup.id)))
    
    return {
        "devices": {
            "total": device_count.scalar(),
            "active": active_devices.scalar(),
            "backup_enabled": backup_enabled.scalar()
        },
        "backups": {
            "total": total_backups.scalar(),
            "successful": successful_backups.scalar(),
            "failed": failed_backups.scalar()
        },
        "groups": {
            "total": group_count.scalar()
        }
    }


@router.get("/scheduler/jobs")
async def get_scheduled_jobs() -> dict:
    """Get list of scheduled backup jobs."""
    scheduler = get_scheduler()
    if not scheduler:
        return {"jobs": [], "running": False}
    
    return {
        "jobs": scheduler.get_scheduled_jobs(),
        "running": scheduler._running
    }


@router.get("/vendors")
async def list_supported_vendors() -> dict:
    """List supported device vendors."""
    from app.drivers import list_supported_vendors
    
    return {
        "vendors": list_supported_vendors(),
        "vendor_details": {
            "huawei": {
                "name": "华为",
                "types": ["switch", "router", "firewall"],
                "protocols": ["ssh", "telnet"]
            },
            "h3c": {
                "name": "华三",
                "types": ["switch", "router"],
                "protocols": ["ssh", "telnet"]
            },
            "fortinet": {
                "name": "飞塔",
                "types": ["firewall"],
                "protocols": ["ssh"]
            }
        }
    }


@router.get("/config")
async def get_public_config() -> dict:
    """Get public configuration info."""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "backup_path": settings.BACKUP_ROOT_PATH,
        "max_history": settings.MAX_BACKUP_HISTORY,
        "scheduler_enabled": settings.SCHEDULER_ENABLED
    }