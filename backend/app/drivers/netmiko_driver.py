"""Netmiko-based driver implementation."""
import asyncio
from typing import Optional
from netmiko import ConnectHandler, NetmikoTimeoutException, NetmikoAuthenticationException
from loguru import logger

from .base import (
    BaseDriver, ConnectionInfo, DeviceConfig,
    ConnectionError, AuthenticationError, CommandError
)


class NetmikoDriver(BaseDriver):
    """Base driver using netmiko library for SSH/Telnet connections."""
    
    def __init__(self, conn_info: ConnectionInfo):
        super().__init__(conn_info)
        self._sync_connection = None
    
    def _get_device_params(self) -> dict:
        """Get netmiko device parameters."""
        return {
            "device_type": self.device_type,
            "host": self.conn_info.host,
            "port": self.conn_info.port,
            "username": self.conn_info.username,
            "password": self.conn_info.password,
            "timeout": self.conn_info.timeout,
            "session_timeout": self.conn_info.timeout,
        }
    
    async def connect(self) -> bool:
        """Connect to device using netmiko."""
        try:
            params = self._get_device_params()
            
            # Run in thread pool since netmiko is synchronous
            loop = asyncio.get_event_loop()
            self._sync_connection = await loop.run_in_executor(
                None,
                lambda: ConnectHandler(**params)
            )
            
            logger.info(f"Connected to {self.conn_info.host}")
            return True
            
        except NetmikoAuthenticationException as e:
            logger.error(f"Authentication failed for {self.conn_info.host}: {e}")
            raise AuthenticationError(f"Authentication failed: {e}")
        except NetmikoTimeoutException as e:
            logger.error(f"Connection timeout for {self.conn_info.host}: {e}")
            raise ConnectionError(f"Connection timeout: {e}")
        except Exception as e:
            logger.error(f"Connection failed for {self.conn_info.host}: {e}")
            raise ConnectionError(f"Connection failed: {e}")
    
    async def disconnect(self) -> None:
        """Disconnect from device."""
        if self._sync_connection:
            try:
                self._sync_connection.disconnect()
                logger.info(f"Disconnected from {self.conn_info.host}")
            except Exception as e:
                logger.warning(f"Error disconnecting: {e}")
            finally:
                self._sync_connection = None
    
    async def send_command(self, command: str, read_timeout: int = 30) -> str:
        """Send command and get output."""
        if not self._sync_connection:
            raise ConnectionError("Not connected")
        
        try:
            loop = asyncio.get_event_loop()
            output = await loop.run_in_executor(
                None,
                lambda: self._sync_connection.send_command(
                    command,
                    read_timeout=read_timeout
                )
            )
            return output
        except Exception as e:
            logger.error(f"Command failed: {command}, error: {e}")
            raise CommandError(f"Command failed: {e}")
    
    async def send_config_set(self, commands: list[str]) -> str:
        """Send configuration commands."""
        if not self._sync_connection:
            raise ConnectionError("Not connected")
        
        try:
            loop = asyncio.get_event_loop()
            output = await loop.run_in_executor(
                None,
                lambda: self._sync_connection.send_config_set(commands)
            )
            return output
        except Exception as e:
            logger.error(f"Config commands failed: {e}")
            raise CommandError(f"Config commands failed: {e}")
    
    async def test_connection(self) -> bool:
        """Test connection."""
        try:
            await self.connect()
            await self.disconnect()
            return True
        except Exception:
            return False
    
    async def get_config(self) -> DeviceConfig:
        """Get device config - must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement get_config")
    
    async def get_device_info(self) -> dict:
        """Get device info - must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement get_device_info")