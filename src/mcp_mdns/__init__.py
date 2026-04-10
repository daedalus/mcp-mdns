"""mcp-mdns: MCP server for mDNS service discovery."""

__version__ = "0.1.2"

__all__ = [
    "mcp",
    "get_zeroconf",
    "close_zeroconf",
    "ResponseFormat",
    "ServiceTypeInput",
    "BrowseServicesInput",
    "ServiceInfoInput",
    "ResolveHostnameInput",
    "RegisterServiceInput",
    "UnregisterServiceInput",
    "mdns_list_service_types",
    "mdns_browse_services",
    "mdns_get_service_info",
    "mdns_resolve_hostname",
    "mdns_register_service",
    "mdns_unregister_service",
]

from .mcp import (
    close_zeroconf,
    get_zeroconf,
    mcp,
    mdns_browse_services,
    mdns_get_service_info,
    mdns_list_service_types,
    mdns_register_service,
    mdns_resolve_hostname,
    mdns_unregister_service,
)
from .models import (
    BrowseServicesInput,
    RegisterServiceInput,
    ResolveHostnameInput,
    ResponseFormat,
    ServiceInfoInput,
    ServiceTypeInput,
    UnregisterServiceInput,
)
