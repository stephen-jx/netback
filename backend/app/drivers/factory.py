"""Driver factory for creating device drivers based on vendor."""
from typing import Type
from .base import BaseDriver, ConnectionInfo
from .huawei import HuaweiDriver, HuaweiFirewallDriver
from .h3c import H3CDriver
from .fortinet import FortinetDriver


# Driver registry mapping vendors to driver classes
DRIVER_REGISTRY: dict[str, Type[BaseDriver]] = {
    "huawei": HuaweiDriver,
    "h3c": H3CDriver,
    "fortinet": FortinetDriver,
    # Aliases
    "华三": H3CDriver,
    "华为": HuaweiDriver,
    "飞塔": FortinetDriver,
    "fortigate": FortinetDriver,
}


def get_driver(vendor: str, conn_info: ConnectionInfo, device_type: str = "switch") -> BaseDriver:
    """
    Get appropriate driver for vendor.
    
    Args:
        vendor: Vendor name (huawei, h3c, fortinet, etc.)
        conn_info: Connection information
        device_type: Device type (switch, router, firewall)
    
    Returns:
        Driver instance for the vendor.
    
    Raises:
        ValueError: If vendor is not supported.
    """
    vendor_lower = vendor.lower().strip()
    
    if vendor_lower not in DRIVER_REGISTRY:
        raise ValueError(
            f"Unsupported vendor: {vendor}. "
            f"Supported vendors: {list(DRIVER_REGISTRY.keys())}"
        )
    
    driver_class = DRIVER_REGISTRY[vendor_lower]
    
    # Special handling for Huawei firewalls
    if vendor_lower == "huawei" and device_type == "firewall":
        return HuaweiFirewallDriver(conn_info)
    
    # Pass device_type to drivers that support it
    if device_type in ("switch", "router"):
        if driver_class in (HuaweiDriver, H3CDriver):
            return driver_class(conn_info, device_type=device_type)
    
    return driver_class(conn_info)


def list_supported_vendors() -> list[str]:
    """Get list of supported vendors."""
    # Return unique vendor names (excluding aliases)
    return ["huawei", "h3c", "fortinet"]