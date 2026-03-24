"""Base driver interface for network device backup."""
from abc import ABC, abstractmethod
from typing import Optional
from dataclasses import dataclass
from enum import Enum


class ConnectionError(Exception):
    """Connection error."""
    pass


class AuthenticationError(Exception):
    """Authentication error."""
    pass


class CommandError(Exception):
    """Command execution error."""
    pass


@dataclass
class DeviceConfig:
    """Device configuration data."""
    hostname: str
    config: str
    raw_output: Optional[str] = None
    model: Optional[str] = None
    serial: Optional[str] = None
    version: Optional[str] = None


@dataclass
class ConnectionInfo:
    """Device connection information."""
    host: str
    port: int = 22
    username: str = ""
    password: str = ""
    protocol: str = "ssh"
    timeout: int = 30
    enable_password: Optional[str] = None


class BaseDriver(ABC):
    """Base driver interface for network device backup."""
    
    # Vendor identifier
    vendor: str = "base"
    
    # Device type mapping for netmiko
    device_type: str = "cisco_ios"
    
    def __init__(self, conn_info: ConnectionInfo):
        self.conn_info = conn_info
        self.connection = None
    
    @abstractmethod
    async def connect(self) -> bool:
        """
        Connect to the device.
        
        Returns:
            True if connection successful, False otherwise.
            
        Raises:
            ConnectionError: If unable to connect.
            AuthenticationError: If authentication fails.
        """
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the device."""
        pass
    
    @abstractmethod
    async def get_config(self) -> DeviceConfig:
        """
        Get the device configuration.
        
        Returns:
            DeviceConfig object containing the configuration.
            
        Raises:
            CommandError: If unable to retrieve configuration.
        """
        pass
    
    @abstractmethod
    async def get_device_info(self) -> dict:
        """
        Get device information (model, serial, version).
        
        Returns:
            Dictionary with device information.
        """
        pass
    
    @abstractmethod
    async def test_connection(self) -> bool:
        """
        Test the connection without getting config.
        
        Returns:
            True if connection successful, False otherwise.
        """
        pass
    
    async def __aenter__(self):
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.disconnect()