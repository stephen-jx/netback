"""Backup scheduler service using APScheduler."""
from datetime import datetime
from typing import Optional
from loguru import logger
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import settings
from app.models import Device
from app.services.backup_service import BackupService


class BackupScheduler:
    """Scheduler for automated backup jobs."""
    
    def __init__(self, session_maker: async_sessionmaker):
        self.session_maker = session_maker
        self.scheduler = AsyncIOScheduler()
        self._running = False
    
    def start(self) -> None:
        """Start the scheduler."""
        if not settings.SCHEDULER_ENABLED:
            logger.info("Scheduler is disabled")
            return
        
        if self._running:
            logger.warning("Scheduler is already running")
            return
        
        # Add default backup job if configured
        if settings.DEFAULT_BACKUP_SCHEDULE:
            self.add_default_job()
        
        self.scheduler.start()
        self._running = True
        logger.info("Backup scheduler started")
    
    def stop(self) -> None:
        """Stop the scheduler."""
        if self._running:
            self.scheduler.shutdown()
            self._running = False
            logger.info("Backup scheduler stopped")
    
    def add_default_job(self) -> None:
        """Add default daily backup job."""
        try:
            self.scheduler.add_job(
                self._run_scheduled_backups,
                CronTrigger.from_crontab(settings.DEFAULT_BACKUP_SCHEDULE),
                id="default_backup_job",
                name="Default Daily Backup",
                replace_existing=True
            )
            logger.info(f"Added default backup job with schedule: {settings.DEFAULT_BACKUP_SCHEDULE}")
        except Exception as e:
            logger.error(f"Failed to add default backup job: {e}")
    
    async def _run_scheduled_backups(self) -> None:
        """Run scheduled backups for all enabled devices."""
        logger.info("Starting scheduled backup run")
        
        async with self.session_maker() as db:
            # Get all devices with backup enabled
            stmt = select(Device).where(
                Device.is_active == True,
                Device.backup_enabled == True
            )
            result = await db.execute(stmt)
            devices = result.scalars().all()
            
            if not devices:
                logger.info("No devices to backup")
                return
            
            backup_service = BackupService(db)
            
            # Run backups
            for device in devices:
                try:
                    # Check if device has custom schedule
                    if device.backup_schedule:
                        # Individual schedule is handled separately
                        continue
                    
                    await backup_service.backup_device(
                        device,
                        triggered_by="scheduler",
                        trigger_type="scheduled"
                    )
                except Exception as e:
                    logger.error(f"Failed to backup device {device.name}: {e}")
        
        logger.info("Scheduled backup run completed")
    
    def add_device_job(self, device_id: int, schedule: str) -> bool:
        """
        Add backup job for a specific device.
        
        Args:
            device_id: Device ID
            schedule: Cron schedule expression
        
        Returns:
            True if job added successfully
        """
        job_id = f"device_backup_{device_id}"
        
        try:
            self.scheduler.add_job(
                self._run_device_backup,
                CronTrigger.from_crontab(schedule),
                id=job_id,
                name=f"Backup for device {device_id}",
                args=[device_id],
                replace_existing=True
            )
            logger.info(f"Added backup job for device {device_id} with schedule: {schedule}")
            return True
        except Exception as e:
            logger.error(f"Failed to add device backup job: {e}")
            return False
    
    def remove_device_job(self, device_id: int) -> bool:
        """Remove backup job for a specific device."""
        job_id = f"device_backup_{device_id}"
        
        try:
            self.scheduler.remove_job(job_id)
            logger.info(f"Removed backup job for device {device_id}")
            return True
        except Exception:
            return False
    
    def update_device_job(self, device_id: int, schedule: Optional[str]) -> bool:
        """
        Update backup job for a device.
        
        Args:
            device_id: Device ID
            schedule: New cron schedule, or None to remove
        
        Returns:
            True if successful
        """
        if schedule:
            return self.add_device_job(device_id, schedule)
        else:
            return self.remove_device_job(device_id)
    
    async def _run_device_backup(self, device_id: int) -> None:
        """Run backup for a specific device."""
        async with self.session_maker() as db:
            stmt = select(Device).where(Device.id == device_id)
            result = await db.execute(stmt)
            device = result.scalar_one_or_none()
            
            if not device:
                logger.warning(f"Device {device_id} not found for scheduled backup")
                return
            
            if not device.is_active or not device.backup_enabled:
                logger.info(f"Device {device_id} is not active or backup disabled, skipping")
                return
            
            backup_service = BackupService(db)
            await backup_service.backup_device(
                device,
                triggered_by="scheduler",
                trigger_type="scheduled"
            )
    
    def get_scheduled_jobs(self) -> list[dict]:
        """Get list of scheduled backup jobs."""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
                "trigger": str(job.trigger)
            })
        return jobs


# Global scheduler instance
scheduler: Optional[BackupScheduler] = None


def init_scheduler(session_maker: async_sessionmaker) -> BackupScheduler:
    """Initialize and return the scheduler."""
    global scheduler
    scheduler = BackupScheduler(session_maker)
    return scheduler


def get_scheduler() -> Optional[BackupScheduler]:
    """Get the scheduler instance."""
    return scheduler