"""Device drivers package."""
from .base import (
    BaseDriver, ConnectionInfo, DeviceConfig,
    ConnectionError, AuthenticationError, CommandError
)
from .factory import get_driver, list_supported_vendors, DRIVER_REGISTRY
from .huawei import HuaweiDriver, HuaweiFirewallDriver
from .h3c import H3CDriver
from .fortinet import FortinetDriver

__all__ = [
    # Base
    "BaseDriver",
    "ConnectionInfo",
    "DeviceConfig",
    "ConnectionError",
    "AuthenticationError",
    "CommandError",
    # Factory
    "get_driver",
    "list_supported_vendors",
    "DRIVER_REGISTRY",
    # Drivers
    "HuaweiDriver",
    "HuaweiFirewallDriver",
    "H3CDriver",
    "FortinetDriver",
]