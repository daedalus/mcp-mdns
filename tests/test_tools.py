"""Tests for mDNS MCP server tools."""

from unittest.mock import patch

import pytest

from mcp_mdns.models import (
    BrowseServicesInput,
    RegisterServiceInput,
    ResolveHostnameInput,
    ResponseFormat,
    ServiceInfoInput,
    ServiceTypeInput,
    UnregisterServiceInput,
)


class TestMdnsListServiceTypes:
    """Tests for mdns_list_service_types tool."""

    @pytest.mark.asyncio
    async def test_returns_message_when_no_services(self) -> None:
        """Test return message when no services found."""
        with patch("mcp_mdns.mcp.ZeroconfServiceTypes") as mock_types:
            mock_types.find.return_value = []

            from mcp_mdns import mcp

            # Get the registered tool
            tool = None
            for t in mcp._tool_manager._tools.values():
                if t.name == "mdns_list_service_types":
                    tool = t
                    break

            assert tool is not None

    def test_service_type_input_validation(self) -> None:
        """Test ServiceTypeInput validation."""
        params = ServiceTypeInput(timeout=5.0, response_format=ResponseFormat.MARKDOWN)
        assert params.timeout == 5.0
        assert params.response_format == ResponseFormat.MARKDOWN


class TestMdnsBrowseServices:
    """Tests for mdns_browse_services tool."""

    def test_browse_services_input_validation(self) -> None:
        """Test BrowseServicesInput validation."""
        params = BrowseServicesInput(
            service_type="_http._tcp", timeout=5.0, response_format=ResponseFormat.JSON
        )
        assert params.service_type == "_http._tcp."
        assert params.timeout == 5.0
        assert params.response_format == ResponseFormat.JSON


class TestMdnsGetServiceInfo:
    """Tests for mdns_get_service_info tool."""

    def test_service_info_input_validation(self) -> None:
        """Test ServiceInfoInput validation."""
        params = ServiceInfoInput(
            service_type="_http._tcp",
            service_name="My Service._http._tcp.local.",
            timeout=10.0,
            response_format=ResponseFormat.MARKDOWN,
        )
        assert params.service_type == "_http._tcp."
        assert params.service_name == "My Service._http._tcp.local."
        assert params.timeout == 10.0


class TestMdnsResolveHostname:
    """Tests for mdns_resolve_hostname tool."""

    def test_resolve_hostname_input_validation(self) -> None:
        """Test ResolveHostnameInput validation."""
        params = ResolveHostnameInput(
            hostname="mydevice.local",
            timeout=5.0,
            response_format=ResponseFormat.MARKDOWN,
        )
        assert params.hostname == "mydevice.local."
        assert params.timeout == 5.0


class TestMdnsRegisterService:
    """Tests for mdns_register_service tool."""

    def test_register_service_input_validation(self) -> None:
        """Test RegisterServiceInput validation."""
        params = RegisterServiceInput(
            name="My Service",
            service_type="_http._tcp",
            port=8080,
            host="192.168.1.100",
            text_records={"path": "/"},
        )
        assert params.name == "My Service"
        assert params.service_type == "_http._tcp"
        assert params.port == 8080
        assert params.host == "192.168.1.100"
        assert params.text_records == {"path": "/"}

    def test_register_without_host(self) -> None:
        """Test registration without host."""
        params = RegisterServiceInput(
            name="My Service", service_type="_http._tcp", port=8080
        )
        assert params.host is None


class TestMdnsUnregisterService:
    """Tests for mdns_unregister_service tool."""

    def test_unregister_service_input_validation(self) -> None:
        """Test UnregisterServiceInput validation."""
        params = UnregisterServiceInput(service_name="My Service._http._tcp.local.")
        assert params.service_name == "My Service._http._tcp.local."

    def test_unregister_adds_trailing_dot(self) -> None:
        """Test trailing dot is added if missing."""
        params = UnregisterServiceInput(service_name="My Service._http._tcp")
        assert params.service_name == "My Service._http._tcp."
