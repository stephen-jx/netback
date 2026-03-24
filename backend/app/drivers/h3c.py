"""H3C (华三) device driver for Comware systems."""
import re
from typing import Optional
from loguru import logger

from .netmiko_driver import NetmikoDriver
from .base import ConnectionInfo, DeviceConfig


class H3CDriver(NetmikoDriver):
    """Driver for H3C Comware-based devices (switches, routers)."""
    
    vendor = "h3c"
    device_type = "hp_comware"  # Netmiko uses hp_comware for H3C
    
    DEVICE_TYPE_MAP = {
        "switch": "hp_comware",
        "router": "hp_comware",
    }
    
    def __init__(self, conn_info: ConnectionInfo, device_type: str = "switch"):
        self._device_category = device_type
        super().__init__(conn_info)
        self.device_type = self.DEVICE_TYPE_MAP.get(device_type, "hp_comware")
    
    async def get_config(self) -> DeviceConfig:
        """Get running configuration from H3C device."""
        hostname = await self._get_hostname()
        
        # Get running config
        config = await self.send_command("display current-configuration")
        config = self._clean_config(config)
        
        return DeviceConfig(
            hostname=hostname,
            config=config,
            raw_output=config
        )
    
    async def get_startup_config(self) -> str:
        """Get startup configuration."""
        try:
            return await self.send_command("display saved-configuration")
        except Exception as e:
            logger.warning(f"Could not get startup config: {e}")
            return ""
    
    async def get_device_info(self) -> dict:
        """Get device information."""
        info = {}
        
        try:
            version_output = await self.send_command("display version")
            info.update(self._parse_version(version_output))
        except Exception as e:
            logger.warning(f"Failed to get version: {e}")
        
        return info
    
    async def _get_hostname(self) -> str:
        """Get device hostname."""
        try:
            output = await self.send_command("display current-configuration | include sysname")
            match = re.search(r"sysname\s+(\S+)", output)
            if match:
                return match.group(1)
        except Exception:
            pass
        return self.conn_info.host
    
    def _clean_config(self, config: str) -> str:
        """Clean up configuration output."""
        lines = config.split('\n')
        cleaned_lines = []
        
        for line in lines:
            if 'display current-configuration' in line.lower():
                continue
            if not cleaned_lines and not line.strip():
                continue
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _parse_version(self, output: str) -> dict:
        """Parse version output."""
        info = {}
        
        # H3C model
        match = re.search(r"H3C\s+(\S+)", output)
        if match:
            info['model'] = match.group(1)
        
        # Comware version
        match = re.search(r"Comware.*?Version\s+([\d.]+)", output, re.IGNORECASE)
        if match:
            info['version'] = match.group(1)
        
        # Serial
        match = re.search(r"Serial\s*Number\s*[:\s]+(\S+)", output, re.IGNORECASE)
        if match:
            info['serial'] = match.group(1)
        
        return info