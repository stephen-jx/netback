"""Huawei device driver for VRP systems."""
import re
from typing import Optional
from loguru import logger

from .netmiko_driver import NetmikoDriver
from .base import ConnectionInfo, DeviceConfig


class HuaweiDriver(NetmikoDriver):
    """Driver for Huawei VRP-based devices (switches, routers, firewalls)."""
    
    vendor = "huawei"
    device_type = "huawei"
    
    # Mapping for different Huawei device types
    DEVICE_TYPE_MAP = {
        "switch": "huawei",
        "router": "huawei",
        "firewall": "huawei",
    }
    
    def __init__(self, conn_info: ConnectionInfo, device_type: str = "switch"):
        self._device_category = device_type
        super().__init__(conn_info)
        self.device_type = self.DEVICE_TYPE_MAP.get(device_type, "huawei")
    
    async def get_config(self) -> DeviceConfig:
        """Get running configuration from Huawei device."""
        # Get hostname
        hostname = await self._get_hostname()
        
        # Get running config
        config = await self.send_command("display current-configuration")
        
        # Clean up the output
        config = self._clean_config(config)
        
        return DeviceConfig(
            hostname=hostname,
            config=config,
            raw_output=config
        )
    
    async def get_startup_config(self) -> str:
        """Get startup configuration."""
        try:
            # Try to get next startup config
            output = await self.send_command("display startup")
            # Parse to find config file
            match = re.search(r"Next startup file:\s*(\S+)", output)
            if match:
                config_file = match.group(1)
                return await self.send_command(f"display saved-configuration")
        except Exception as e:
            logger.warning(f"Could not get startup config: {e}")
        
        # Fallback to saved config
        return await self.send_command("display saved-configuration")
    
    async def get_device_info(self) -> dict:
        """Get device information."""
        info = {}
        
        try:
            # Get version info
            version_output = await self.send_command("display version")
            info.update(self._parse_version(version_output))
        except Exception as e:
            logger.warning(f"Failed to get version: {e}")
        
        try:
            # Get device info
            device_output = await self.send_command("display device")
            info.update(self._parse_device(device_output))
        except Exception as e:
            logger.warning(f"Failed to get device info: {e}")
        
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
        
        # Fallback to IP
        return self.conn_info.host
    
    def _clean_config(self, config: str) -> str:
        """Clean up configuration output."""
        # Remove the command echo and trailing prompts
        lines = config.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Skip command echo
            if 'display current-configuration' in line.lower():
                continue
            # Skip empty lines at start
            if not cleaned_lines and not line.strip():
                continue
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _parse_version(self, output: str) -> dict:
        """Parse version output."""
        info = {}
        
        # Model/Platform
        match = re.search(r"HUAWEI[,\s]+(\S+)", output, re.IGNORECASE)
        if match:
            info['model'] = match.group(1)
        
        # Version
        match = re.search(r"VRP.*?Version\s+([\d.]+)", output, re.IGNORECASE)
        if match:
            info['version'] = match.group(1)
        
        # Serial number
        match = re.search(r"ESN\s*:\s*(\S+)", output)
        if match:
            info['serial'] = match.group(1)
        
        return info
    
    def _parse_device(self, output: str) -> dict:
        """Parse device output."""
        info = {}
        
        # Try to get serial from device info
        match = re.search(r"Slot\s+\d+.*?(\d{20,})", output)
        if match:
            info['serial'] = match.group(1)
        
        return info


class HuaweiFirewallDriver(HuaweiDriver):
    """Driver for Huawei USG firewalls."""
    
    def __init__(self, conn_info: ConnectionInfo):
        super().__init__(conn_info, device_type="firewall")
    
    async def get_config(self) -> DeviceConfig:
        """Get firewall configuration."""
        hostname = await self._get_hostname()
        
        # Firewall config might be different
        config = await self.send_command("display current-configuration")
        config = self._clean_config(config)
        
        return DeviceConfig(
            hostname=hostname,
            config=config,
            raw_output=config
        )