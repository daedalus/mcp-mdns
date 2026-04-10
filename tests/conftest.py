"""Test fixtures for mcp-mdns."""

from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def mock_zeroconf() -> MagicMock:
    """Mock Zeroconf instance."""
    with patch("mcp_mdns.mcp.Zeroconf") as mock:
        yield mock


@pytest.fixture
def mock_service_info() -> MagicMock:
    """Mock ServiceInfo instance."""
    mock = MagicMock()
    mock.name = "Test Service._http._tcp.local."
    mock.type = "_http._tcp.local."
    mock.server = "test.local"
    mock.port = 8080
    mock.addresses = [b"\xc0\xa8\x01\x64"]  # 192.168.1.100
    mock.properties = {b"path": b"/"}
    return mock


@pytest.fixture
def mock_service_types() -> list[str]:
    """Mock service types response."""
    return ["_http._tcp.local.", "_printer._tcp.local.", "_airplay._tcp.local."]


@pytest.fixture
def mock_service_browser() -> MagicMock:
    """Mock ServiceBrowser."""
    with patch("mcp_mdns.mcp.ServiceBrowser") as mock:
        yield mock
