"""Fortinet FortiGate firewall driver."""
import re
from typing import Optional
from loguru import logger

from .netmiko_driver import NetmikoDriver
from .base import ConnectionInfo, DeviceConfig


class FortinetDriver(NetmikoDriver):
    """Driver for Fortinet FortiGate firewalls."""
    
    vendor = "fortinet"
    device_type = "fortinet"
    
    def __init__(self, conn_info: ConnectionInfo):
        super().__init__(conn_info)
    
    async def get_config(self) -> DeviceConfig:
        """Get full configuration from FortiGate."""
        hostname = await self._get_hostname()
        
        # Get full config
        config = await self.send_command("show full-configuration")
        config = self._clean_config(config)
        
        return DeviceConfig(
            hostname=hostname,
            config=config,
            raw_output=config
        )
    
    async def get_partial_config(self, scope: str = "global") -> str:
        """
        Get partial configuration.
        
        Args:
            scope: "global", "vdom", or specific VDOM name
        """
        if scope != "global":
            await self.send_command(f"config vdom")
            await self.send_command(f"edit {scope}")
        
        return await self.send_command("show")
    
    async def get_device_info(self) -> dict:
        """Get device information."""
        info = {}
        
        try:
            # Get system status
            status_output = await self.send_command("get system status")
            info.update(self._parse_status(status_output))
        except Exception as e:
            logger.warning(f"Failed to get system status: {e}")
        
        try:
            # Get version
            version_output = await self.send_command("get system version")
            if not info.get('version'):
                match = re.search(r"Version:\s*(\S+)", version_output)
                if match:
                    info['version'] = match.group(1)
        except Exception as e:
            logger.warning(f"Failed to get version: {e}")
        
        return info
    
    async def _get_hostname(self) -> str:
        """Get device hostname."""
        try:
            # Get hostname from system settings
            output = await self.send_command("get system global")
            match = re.search(r"hostname\s*:\s*(\S+)", output)
            if match:
                return match.group(1)
        except Exception:
            pass
        
        # Fallback to checking the prompt
        return self.conn_info.host
    
    def _clean_config(self, config: str) -> str:
        """Clean up configuration output."""
        lines = config.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Skip command echo
            if 'show full-configuration' in line:
                continue
            # Skip empty start
            if not cleaned_lines and not line.strip():
                continue
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _parse_status(self, output: str) -> dict:
        """Parse system status output."""
        info = {}
        
        # Model
        match = re.search(r"Model\s*:\s*(\S+)", output)
        if match:
            info['model'] = match.group(1)
        
        # Version
        match = re.search(r"Version\s*:\s*(\S+)", output)
        if match:
            info['version'] = match.group(1)
        
        # Serial
        match = re.search(r"Serial\s*Number\s*:\s*(\S+)", output, re.IGNORECASE)
        if match:
            info['serial'] = match.group(1)
        
        # Hostname
        match = re.search(r"Host\s*name\s*:\s*(\S+)", output, re.IGNORECASE)
        if match:
            info['hostname'] = match.group(1)
        
        return info