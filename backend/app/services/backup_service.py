"""Backup service for managing device configuration backups."""
import os
import hashlib
import asyncio
from datetime import datetime
from typing import Optional
from pathlib import Path
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models import Device, BackupRecord, BackupStatus
from app.drivers import get_driver, ConnectionInfo, ConnectionError, AuthenticationError, CommandError


class BackupService:
    """Service for performing device configuration backups."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.backup_root = Path(settings.BACKUP_ROOT_PATH)
        self._ensure_backup_dir()
    
    def _ensure_backup_dir(self) -> None:
        """Ensure backup directory exists."""
        self.backup_root.mkdir(parents=True, exist_ok=True)
    
    async def backup_device(
        self,
        device: Device,
        triggered_by: Optional[str] = None,
        trigger_type: str = "manual"
    ) -> BackupRecord:
        """
        Perform backup for a single device.
        
        Args:
            device: Device to backup
            triggered_by: Username who triggered the backup
            trigger_type: Type of trigger (manual, scheduled, api)
        
        Returns:
            BackupRecord with result
        """
        # Create backup record
        backup = BackupRecord(
            device_id=device.id,
            status=BackupStatus.RUNNING,
            trigger_type=trigger_type,
            triggered_by=triggered_by,
            started_at=datetime.utcnow()
        )
        self.db.add(backup)
        await self.db.commit()
        await self.db.refresh(backup)
        
        try:
            # Get previous backup for comparison
            previous_backup = await self._get_previous_backup(device.id)
            
            # Create driver and connect
            conn_info = ConnectionInfo(
                host=device.ip_address,
                port=device.port,
                username=device.username,
                password=device.password,
                protocol=device.protocol.value,
                timeout=settings.SSH_TIMEOUT,
                enable_password=device.enable_password
            )
            
            driver = get_driver(device.vendor.value, conn_info, device.device_type.value)
            
            # Connect and get config
            await driver.connect()
            config_data = await driver.get_config()
            await driver.disconnect()
            
            # Save config file
            file_path = self._save_config(
                device_id=device.id,
                device_name=device.name,
                config=config_data.config,
                timestamp=backup.started_at
            )
            
            # Calculate checksum
            checksum = self._calculate_checksum(config_data.config)
            
            # Compare with previous backup
            has_changes = None
            config_diff = None
            if previous_backup and previous_backup.checksum:
                has_changes = checksum != previous_backup.checksum
                if has_changes:
                    config_diff = await self._generate_diff(
                        previous_backup.file_path,
                        file_path
                    )
            
            # Update backup record
            backup.status = BackupStatus.SUCCESS
            backup.file_path = file_path
            backup.file_size = os.path.getsize(file_path)
            backup.checksum = checksum
            backup.completed_at = datetime.utcnow()
            backup.duration_seconds = int((backup.completed_at - backup.started_at).total_seconds())
            backup.has_changes = has_changes
            backup.config_diff = config_diff
            
            # Update device last backup info
            device.last_backup_at = backup.completed_at
            device.last_backup_status = "success"
            
            await self.db.commit()
            await self.db.refresh(backup)
            
            logger.info(f"Backup completed for device {device.name} ({device.ip_address})")
            
            # Cleanup old backups
            await self._cleanup_old_backups(device.id)
            
            return backup
            
        except (ConnectionError, AuthenticationError, CommandError) as e:
            logger.error(f"Backup failed for device {device.name}: {e}")
            
            backup.status = BackupStatus.FAILED
            backup.error_message = str(e)
            backup.completed_at = datetime.utcnow()
            backup.duration_seconds = int((backup.completed_at - backup.started_at).total_seconds())
            
            device.last_backup_status = "failed"
            
            await self.db.commit()
            await self.db.refresh(backup)
            
            return backup
            
        except Exception as e:
            logger.exception(f"Unexpected error during backup for device {device.name}")
            
            backup.status = BackupStatus.FAILED
            backup.error_message = f"Unexpected error: {str(e)}"
            backup.completed_at = datetime.utcnow()
            
            device.last_backup_status = "failed"
            
            await self.db.commit()
            await self.db.refresh(backup)
            
            return backup
    
    async def backup_multiple_devices(
        self,
        device_ids: list[int],
        triggered_by: Optional[str] = None,
        trigger_type: str = "manual"
    ) -> list[BackupRecord]:
        """
        Backup multiple devices concurrently.
        
        Args:
            device_ids: List of device IDs to backup
            triggered_by: Username who triggered
            trigger_type: Trigger type
        
        Returns:
            List of BackupRecords
        """
        results = []
        
        # Get devices
        for device_id in device_ids:
            stmt = select(Device).where(Device.id == device_id, Device.is_active == True)
            result = await self.db.execute(stmt)
            device = result.scalar_one_or_none()
            
            if device:
                results.append(await self.backup_device(device, triggered_by, trigger_type))
            else:
                logger.warning(f"Device not found or inactive: {device_id}")
        
        return results
    
    def _save_config(
        self,
        device_id: int,
        device_name: str,
        config: str,
        timestamp: datetime
    ) -> str:
        """Save configuration to file."""
        # Create device backup directory
        device_dir = self.backup_root / str(device_id)
        device_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate filename with timestamp
        safe_name = device_name.replace("/", "_").replace("\\", "_")
        filename = f"{safe_name}_{timestamp.strftime('%Y%m%d_%H%M%S')}.cfg"
        file_path = device_dir / filename
        
        # Write config
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(config)
        
        logger.debug(f"Saved config to {file_path}")
        return str(file_path)
    
    def _calculate_checksum(self, content: str) -> str:
        """Calculate SHA256 checksum."""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    
    async def _get_previous_backup(self, device_id: int) -> Optional[BackupRecord]:
        """Get the most recent successful backup for a device."""
        stmt = (
            select(BackupRecord)
            .where(
                BackupRecord.device_id == device_id,
                BackupRecord.status == BackupStatus.SUCCESS
            )
            .order_by(BackupRecord.completed_at.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def _generate_diff(self, old_file: str, new_file: str) -> str:
        """Generate diff between two config files."""
        try:
            from diff_match_patch import diff_match_patch
            
            with open(old_file, 'r') as f:
                old_content = f.read()
            with open(new_file, 'r') as f:
                new_content = f.read()
            
            dmp = diff_match_patch()
            diffs = dmp.diff_main(old_content, new_content)
            dmp.diff_cleanupSemantic(diffs)
            
            # Format as unified diff style
            diff_text = dmp.diff_prettyHtml(diffs)
            return diff_text
            
        except Exception as e:
            logger.warning(f"Failed to generate diff: {e}")
            return f"Diff generation failed: {str(e)}"
    
    async def _cleanup_old_backups(self, device_id: int) -> None:
        """Remove old backups exceeding max history."""
        stmt = (
            select(BackupRecord)
            .where(
                BackupRecord.device_id == device_id,
                BackupRecord.status == BackupStatus.SUCCESS,
                BackupRecord.file_path.isnot(None)
            )
            .order_by(BackupRecord.completed_at.desc())
        )
        result = await self.db.execute(stmt)
        backups = result.scalars().all()
        
        # Remove backups exceeding max history
        if len(backups) > settings.MAX_BACKUP_HISTORY:
            for backup in backups[settings.MAX_BACKUP_HISTORY:]:
                try:
                    if backup.file_path and os.path.exists(backup.file_path):
                        os.remove(backup.file_path)
                        logger.debug(f"Removed old backup: {backup.file_path}")
                except Exception as e:
                    logger.warning(f"Failed to remove backup file {backup.file_path}: {e}")
                
                await self.db.delete(backup)
            
            await self.db.commit()
    
    async def test_device_connection(self, device: Device) -> tuple[bool, str]:
        """
        Test connection to a device.
        
        Returns:
            Tuple of (success, message)
        """
        try:
            conn_info = ConnectionInfo(
                host=device.ip_address,
                port=device.port,
                username=device.username,
                password=device.password,
                protocol=device.protocol.value,
                timeout=settings.SSH_TIMEOUT,
                enable_password=device.enable_password
            )
            
            driver = get_driver(device.vendor.value, conn_info, device.device_type.value)
            
            success = await driver.test_connection()
            
            if success:
                return True, "Connection successful"
            else:
                return False, "Connection failed"
                
        except AuthenticationError as e:
            return False, f"Authentication failed: {str(e)}"
        except ConnectionError as e:
            return False, f"Connection error: {str(e)}"
        except Exception as e:
            return False, f"Unexpected error: {str(e)}"