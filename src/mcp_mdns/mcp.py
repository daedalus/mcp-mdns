"""MCP server implementation for mDNS service discovery."""

import asyncio
import json

from mcp.server.fastmcp import FastMCP

from .models import (
    BrowseServicesInput,
    RegisterServiceInput,
    ResolveHostnameInput,
    ResponseFormat,
    ServiceInfoInput,
    ServiceTypeInput,
    UnregisterServiceInput,
)

try:
    from zeroconf import (
        ServiceBrowser,
        ServiceInfo,
        ServiceListener,
        Zeroconf,
        ZeroconfServiceTypes,
    )
except ImportError:
    raise ImportError("Please install zeroconf: pip install zeroconf")

mcp = FastMCP("mdns")

_zeroconf: Zeroconf | None = None
_registered_services: list[str] = []


def get_zeroconf() -> Zeroconf:
    """Get or create the global Zeroconf instance."""
    global _zeroconf
    if _zeroconf is None:
        _zeroconf = Zeroconf()
    return _zeroconf


def close_zeroconf() -> None:
    """Close the global Zeroconf instance."""
    global _zeroconf
    if _zeroconf is not None:
        _zeroconf.close()
        _zeroconf = None


async def _async_get_service_info(
    zc: Zeroconf, service_type: str, service_name: str, timeout: float
) -> ServiceInfo | None:
    """Asynchronously request service info."""
    info = ServiceInfo(service_type, service_name)
    await info.async_request(zc, timeout)
    return info


class _SimpleServiceListener(ServiceListener):
    """Simple listener for service discovery."""

    def __init__(self) -> None:
        self.services: list[str] = []

    def add_service(self, _zc: Zeroconf, _type_: str, name: str) -> None:  # noqa: ARG002
        self.services.append(name)

    def remove_service(self, _zc: Zeroconf, _type_: str, name: str) -> None:  # noqa: ARG002
        if name in self.services:
            self.services.remove(name)

    def update_service(self, _zc: Zeroconf, _type_: str, name: str) -> None:  # noqa: ARG002
        pass


@mcp.tool(
    name="mdns_list_service_types",
    annotations={  # type: ignore[arg-type]
        "title": "List mDNS Service Types",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def mdns_list_service_types(params: ServiceTypeInput) -> str:
    """List all service types advertised on the local network via mDNS.

    This tool queries the local network for all advertised mDNS service types.
    Common service types include _http._tcp (web servers), _printer._tcp (printers),
    _airplay._tcp (Apple TV), _smb._tcp (SMB shares), and many others.

    Args:
        params (ServiceTypeInput): Validated input parameters containing:
            - timeout (Optional[float]): Query timeout in seconds (default: 5.0)
            - response_format (ResponseFormat): Output format preference

    Returns:
        str: Formatted list of discovered service types or error message

    Example:
        >>> mdns_list_service_types(ServiceTypeInput(timeout=5.0, response_format=ResponseFormat.MARKDOWN))
        "# mDNS Service Types\\n\\nFound 3 service type(s):\\n\\n- _http._tcp\\n- _printer._tcp\\n- _airplay._tcp"
    """
    try:
        timeout_value: float = params.timeout if params.timeout is not None else 5.0
        service_types = ZeroconfServiceTypes.find(timeout=timeout_value)

        if not service_types:
            return "No service types found on the network."

        types_list = sorted([st.strip(".") for st in service_types])

        if params.response_format == ResponseFormat.JSON:
            return json.dumps(
                {"service_types": types_list, "count": len(types_list)}, indent=2
            )

        lines = ["# mDNS Service Types", ""]
        lines.append(f"Found {len(types_list)} service type(s):")
        lines.append("")
        for st in types_list:
            lines.append(f"- {st}")
        return "\n".join(lines)

    except Exception as e:
        return f"Error discovering service types: {type(e).__name__}: {str(e)}"


@mcp.tool(
    name="mdns_browse_services",
    annotations={  # type: ignore[arg-type]
        "title": "Browse mDNS Services",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def mdns_browse_services(params: BrowseServicesInput) -> str:
    """Browse for services of a specific type on the local network.

    This tool searches for all services matching a given type (e.g., _http._tcp, _printer._tcp).
    It returns the names of all discovered services that can be used with mdns_get_service_info
    to retrieve detailed information.

    Args:
        params (BrowseServicesInput): Validated input parameters containing:
            - service_type (str): Service type to search for (e.g., '_http._tcp')
            - timeout (Optional[float]): Query timeout in seconds (default: 5.0)
            - response_format (ResponseFormat): Output format preference

    Returns:
        str: List of discovered services or error message

    Example:
        >>> mdns_browse_services(BrowseServicesInput(service_type="_http._tcp", timeout=5.0))
        "# Services of Type: _http._tcp\\n\\nFound 1 service(s):\\n\\n- My Server._http._tcp.local."
    """
    try:
        zc = get_zeroconf()

        service_type = params.service_type
        if not service_type.endswith("."):
            service_type = service_type + "."

        listener = _SimpleServiceListener()
        browser = ServiceBrowser(zc, service_type, listener)

        timeout_value: float = params.timeout if params.timeout is not None else 5.0
        await asyncio.sleep(timeout_value)
        browser.cancel()

        if not listener.services:
            return f"No services found for type '{service_type.strip('.')}'."

        services = sorted(listener.services)

        if params.response_format == ResponseFormat.JSON:
            return json.dumps(
                {
                    "service_type": service_type.strip("."),
                    "services": services,
                    "count": len(services),
                },
                indent=2,
            )

        lines = [f"# Services of Type: {service_type.strip('.')}", ""]
        lines.append(f"Found {len(services)} service(s):")
        lines.append("")
        for svc in services:
            lines.append(f"- {svc}")

        return "\n".join(lines)

    except Exception as e:
        return f"Error browsing services: {type(e).__name__}: {str(e)}"


@mcp.tool(
    name="mdns_get_service_info",
    annotations={  # type: ignore[arg-type]
        "title": "Get mDNS Service Info",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def mdns_get_service_info(params: ServiceInfoInput) -> str:
    """Get detailed information about a specific mDNS service.

    This tool retrieves complete information about a discovered service including:
    - Hostname and IP addresses
    - Port number
    - TXT records (metadata)
    - Service type and name

    Args:
        params (ServiceInfoInput): Validated input parameters containing:
            - service_type (str): Service type (e.g., '_http._tcp.local.')
            - service_name (str): Full service name from browse results
            - timeout (Optional[float]): Query timeout in seconds (default: 10.0)
            - response_format (ResponseFormat): Output format preference

    Returns:
        str: Detailed service information or error message

    Example:
        >>> mdns_get_service_info(ServiceInfoInput(service_type="_http._tcp", service_name="My Server._http._tcp.local."))
        "# Service: My Server._http._tcp.local.\\n\\n**Type**: _http._tcp.local.\\n**Server**: myserver.local\\n**Port**: 8080\\n**Addresses**: 192.168.1.100"
    """
    try:
        zc = get_zeroconf()

        service_type = params.service_type
        service_name = params.service_name

        if not service_type.endswith("."):
            service_type = service_type + "."
        if not service_name.endswith("."):
            service_name = service_name + "."

        timeout_value: float = params.timeout if params.timeout is not None else 10.0
        info = await _async_get_service_info(
            zc, service_type, service_name, timeout_value
        )

        if not info or not info.addresses:
            return f"Service '{service_name}' not found or timed out."

        addresses = info.addresses
        ips = []
        for addr in addresses:
            if len(addr) == 4:
                ips.append(".".join(map(str, addr)))
            elif len(addr) == 16:
                ips.append(":" + ":".join(f"{b:02x}" for b in addr))

        txt_records: dict[str, str] = {}
        if info.properties:
            for k, v in info.properties.items():
                try:
                    key_str = k.decode("utf-8") if isinstance(k, bytes) else str(k)
                    val_str = (
                        v.decode("utf-8")
                        if v and isinstance(v, bytes)
                        else str(v)
                        if v
                        else ""
                    )
                    txt_records[key_str] = val_str
                except Exception:
                    key_str = k.decode("utf-8") if isinstance(k, bytes) else str(k)
                    txt_records[key_str] = str(v)

        server_str = ""
        if info.server:
            server_str = (
                info.server.decode("utf-8")
                if isinstance(info.server, bytes)
                else str(info.server)
            )

        service_data = {
            "name": info.name,
            "type": info.type,
            "server": server_str,
            "port": info.port,
            "addresses": ips,
            "txt_records": txt_records,
        }

        if params.response_format == ResponseFormat.JSON:
            return json.dumps(service_data, indent=2)

        lines = [f"# Service: {info.name}", ""]
        lines.append(f"**Type**: {info.type}")
        lines.append(f"**Server**: {server_str}")
        lines.append(f"**Port**: {info.port}")
        lines.append(f"**Addresses**: {', '.join(ips)}")

        if txt_records:
            lines.append("")
            lines.append("**TXT Records**:")
            for k, v in txt_records.items():  # type: ignore[assignment]
                lines.append(f"  - {k}: {v}")  # type: ignore[str-bytes-safe]

        return "\n".join(lines)

    except Exception as e:
        return f"Error getting service info: {type(e).__name__}: {str(e)}"


@mcp.tool(
    name="mdns_resolve_hostname",
    annotations={  # type: ignore[arg-type]
        "title": "Resolve mDNS Hostname",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def mdns_resolve_hostname(params: ResolveHostnameInput) -> str:
    """Resolve an mDNS hostname (.local) to IP addresses.

    This tool resolves a local network hostname (ending in .local) to its IP address(es).
    This is useful for finding the IP address of devices that don't have static IPs but
    have registered with mDNS/Bonjour.

    Args:
        params (ResolveHostnameInput): Validated input parameters containing:
            - hostname (str): Hostname to resolve (e.g., 'mydevice.local')
            - timeout (Optional[float]): Query timeout in seconds (default: 5.0)
            - response_format (ResponseFormat): Output format preference

    Returns:
        str: Resolved IP addresses or error message

    Example:
        >>> mdns_resolve_hostname(ResolveHostnameInput(hostname="raspberrypi.local", timeout=5.0))
        "# Resolution: raspberrypi.local\\n\\n**IP Address**: 192.168.1.50"
    """
    try:
        zc = get_zeroconf()

        hostname = params.hostname
        if not hostname.endswith("."):
            hostname = hostname + "."

        service_type = "_http._tcp.local."

        timeout_value: float = params.timeout if params.timeout is not None else 5.0
        info = ServiceInfo(service_type, hostname)
        found = await info.async_request(zc, timeout_value)

        if not found or not info.addresses:
            info = ServiceInfo("_device-info._tcp.local.", hostname)
            found = await info.async_request(zc, timeout_value)

        if not found or not info.addresses:
            return f"Could not resolve hostname '{hostname.strip('.')}'"

        ips = []
        for addr in info.addresses:
            if len(addr) == 4:
                ips.append(".".join(map(str, addr)))
            elif len(addr) == 16:
                ips.append(":" + ":".join(f"{b:02x}" for b in addr))

        if params.response_format == ResponseFormat.JSON:
            return json.dumps(
                {"hostname": hostname.strip("."), "addresses": ips, "count": len(ips)},
                indent=2,
            )

        lines = [f"# Resolution: {hostname.strip('.')}", ""]
        if len(ips) == 1:
            lines.append(f"**IP Address**: {ips[0]}")
        else:
            lines.append("**IP Addresses**:")
            for ip in ips:
                lines.append(f"  - {ip}")

        return "\n".join(lines)

    except Exception as e:
        return f"Error resolving hostname: {type(e).__name__}: {str(e)}"


@mcp.tool(
    name="mdns_register_service",
    annotations={  # type: ignore[arg-type]
        "title": "Register mDNS Service",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
async def mdns_register_service(params: RegisterServiceInput) -> str:
    """Register a new service on the local network via mDNS.

    This tool registers a service so other devices on the network can discover it.
    The service will be advertised with the specified type, port, and optional TXT records.

    Args:
        params (RegisterServiceInput): Validated input parameters containing:
            - name (str): Service name (e.g., 'My Web Server')
            - service_type (str): Service type (e.g., '_http._tcp')
            - port (int): Port number
            - host (Optional[str]): Host IP (auto-detected if not provided)
            - text_records (Optional[Dict[str, str]]): TXT record key-value pairs

    Returns:
        str: Registration result or error message

    Example:
        >>> mdns_register_service(RegisterServiceInput(name="MyServer", service_type="_http._tcp", port=8080))
        "Successfully registered service: MyServer._http._tcp.local. on port 8080"
    """
    try:
        zc = get_zeroconf()

        service_type = params.service_type
        if not service_type.endswith("."):
            service_type = service_type + "."

        full_name = f"{params.name}.{service_type}"

        if params.host:
            host = params.host
        else:
            host = "local."

        if not host.endswith("."):
            host = host + "."

        info = ServiceInfo(service_type, full_name)
        info.port = params.port
        info.server = host

        if params.text_records:
            text_data = b"".join(
                k.encode() + b"=" + v.encode() for k, v in params.text_records.items()
            )
            info.text = [text_data]  # type: ignore[assignment]

        zc.register_service(info)
        _registered_services.append(full_name)

        return f"Successfully registered service: {full_name} on port {params.port}"

    except Exception as e:
        return f"Error registering service: {type(e).__name__}: {str(e)}"


@mcp.tool(
    name="mdns_unregister_service",
    annotations={  # type: ignore[arg-type]
        "title": "Unregister mDNS Service",
        "readOnlyHint": False,
        "destructiveHint": True,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def mdns_unregister_service(params: UnregisterServiceInput) -> str:
    """Unregister a previously registered mDNS service.

    This tool removes a service from the local network, stopping its advertisement.

    Args:
        params (UnregisterServiceInput): Validated input parameters containing:
            - service_name (str): Service name to unregister

    Returns:
        str: Unregistration result or error message

    Example:
        >>> mdns_unregister_service(UnregisterServiceInput(service_name="MyServer._http._tcp.local."))
        "Successfully unregistered service: MyServer._http._tcp.local."
    """
    try:
        zc = get_zeroconf()

        service_name = params.service_name
        if not service_name.endswith("."):
            service_name = service_name + "."

        info = ServiceInfo(service_name, service_name)
        zc.unregister_service(info)

        if service_name in _registered_services:
            _registered_services.remove(service_name)

        return f"Successfully unregistered service: {service_name}"

    except Exception as e:
        return f"Error unregistering service: {type(e).__name__}: {str(e)}"


if __name__ == "__main__":
    try:
        mcp.run()
    finally:
        close_zeroconf()
