# SPEC.md — mcp-mdns

## Purpose

MCP server that exposes mDNS (Multicast DNS) service discovery functionality via the Model Context Protocol. Enables LLMs to discover and query zero-configuration network services on the local network.

## Scope

### What IS in scope
- List all advertised service types on the local network
- Browse for services of a specific type (e.g., _http._tcp, _printer._tcp)
- Get detailed information about a service (host, port, TXT records)
- Resolve .local hostnames to IP addresses
- Register new services on the network
- Unregister previously registered services

### What is NOT in scope
- Direct DNS resolution (non-.local domains)
- Service monitoring/continuous updates
- Multiple network interface selection
- IPv6-specific operations (currently limited in zeroconf)

## Public API / Interface

### MCP Tools

| Tool | Signature | Description |
|------|-----------|-------------|
| `mdns_list_service_types` | `(timeout?: float, response_format?: "markdown"\|"json")` -> str | List all service types advertised on the network |
| `mdns_browse_services` | `(service_type: str, timeout?: float, response_format?: "markdown"\|"json")` -> str | Browse for services of a specific type |
| `mdns_get_service_info` | `(service_type: str, service_name: str, timeout?: float, response_format?: "markdown"\|"json")` -> str | Get detailed info about a specific service |
| `mdns_resolve_hostname` | `(hostname: str, timeout?: float, response_format?: "markdown"\|"json")` -> str | Resolve a .local hostname to IP addresses |
| `mdns_register_service` | `(name: str, service_type: str, port: int, host?: str, text_records?: dict)` -> str | Register a new service on the network |
| `mdns_unregister_service` | `(service_name: str)` -> str | Unregister a previously registered service |

### CLI

```bash
mcp-mdns --help
```

## Data Formats

### Input Validation
- Service types: string, must include transport protocol (tcp/udp), e.g., `_http._tcp`
- Hostnames: string, must end with `.local` (auto-appended if missing)
- Ports: integer, range 1-65535
- Timeouts: float, range 0-60 seconds, default 5.0

### Output Formats
- **Markdown**: Human-readable formatted output with headers, lists
- **JSON**: Machine-readable structured data with all fields

## Edge Cases

1. **No services found** - Return informative message about empty result
2. **Service disappears during query** - Handle gracefully, return partial results or timeout message
3. **Network interface unavailable** - Return clear error message
4. **Timeout during discovery** - Return timeout message with suggestion to increase timeout
5. **Invalid service type format** - Validate input, return actionable error message
6. **Service registration conflict** - Return error about already registered service
7. **Hostname not found** - Return clear "could not resolve" message
8. **Invalid TXT records** - Validate and return error for malformed key-value pairs

## Performance & Constraints

- All network operations are asynchronous (async/await)
- Default timeout: 5 seconds (configurable up to 60 seconds)
- Service discovery uses multicast UDP to 224.0.0.251:5353
- Must work on Python 3.11+
- Dependencies: zeroconf, pydantic, mcp (fastmcp)