"""Tests for mDNS MCP server tools."""

from unittest.mock import MagicMock, patch

import pytest

from mcp_mdns.mcp import (
    _SimpleServiceListener,
    close_zeroconf,
    get_zeroconf,
    mdns_browse_services,
    mdns_get_service_info,
    mdns_list_service_types,
)
from mcp_mdns.models import (
    BrowseServicesInput,
    ResponseFormat,
    ServiceInfoInput,
    ServiceTypeInput,
)


class TestMdnsListServiceTypes:
    """Tests for mdns_list_service_types tool."""

    @pytest.mark.asyncio
    async def test_no_services_found(self) -> None:
        """Test when no services are found."""
        with patch("mcp_mdns.mcp.ZeroconfServiceTypes") as mock_types:
            mock_types.find.return_value = []
            result = await mdns_list_service_types(
                ServiceTypeInput(timeout=1.0, response_format=ResponseFormat.MARKDOWN)
            )
            assert "No service types found" in result

    @pytest.mark.asyncio
    async def test_returns_json_format(self) -> None:
        """Test JSON output format."""
        with patch("mcp_mdns.mcp.ZeroconfServiceTypes") as mock_types:
            mock_types.find.return_value = ["_http._tcp.local."]
            result = await mdns_list_service_types(
                ServiceTypeInput(timeout=1.0, response_format=ResponseFormat.JSON)
            )
            assert "_http._tcp" in result
            assert "service_types" in result

    @pytest.mark.asyncio
    async def test_returns_markdown_format(self) -> None:
        """Test markdown output format."""
        with patch("mcp_mdns.mcp.ZeroconfServiceTypes") as mock_types:
            mock_types.find.return_value = ["_http._tcp.local.", "_printer._tcp.local."]
            result = await mdns_list_service_types(
                ServiceTypeInput(timeout=1.0, response_format=ResponseFormat.MARKDOWN)
            )
            assert "mDNS Service Types" in result
            assert "_http._tcp" in result
            assert "_printer._tcp" in result


class TestMdnsBrowseServices:
    """Tests for mdns_browse_services tool."""

    @pytest.mark.asyncio
    async def test_no_services_found(self) -> None:
        """Test when no services match the type."""
        with (
            patch("mcp_mdns.mcp.get_zeroconf") as mock_get_zc,
            patch("mcp_mdns.mcp.ServiceBrowser"),
        ):
            mock_zc = MagicMock()
            mock_get_zc.return_value = mock_zc
            result = await mdns_browse_services(
                BrowseServicesInput(service_type="_http._tcp.local.", timeout=0.1)
            )
            assert "No services found" in result

    @pytest.mark.asyncio
    async def test_returns_json_format(self) -> None:
        """Test JSON output format."""
        with (
            patch("mcp_mdns.mcp.get_zeroconf") as mock_get_zc,
            patch("mcp_mdns.mcp.ServiceBrowser"),
        ):
            mock_zc = MagicMock()
            mock_get_zc.return_value = mock_zc
            result = await mdns_browse_services(
                BrowseServicesInput(
                    service_type="_http._tcp.local.",
                    timeout=0.1,
                    response_format=ResponseFormat.JSON,
                )
            )
            assert "_http._tcp" in result


class TestMdnsGetServiceInfo:
    """Tests for mdns_get_service_info tool."""

    @pytest.mark.asyncio
    async def test_service_not_found(self) -> None:
        """Test when service is not found."""
        with patch("mcp_mdns.mcp._async_get_service_info") as mock_get_info:
            mock_get_info.return_value = None
            result = await mdns_get_service_info(
                ServiceInfoInput(
                    service_type="_http._tcp",
                    service_name="test._http._tcp.local.",
                    timeout=1.0,
                )
            )
            assert "not found or timed out" in result

    @pytest.mark.asyncio
    async def test_service_found_returns_info(self) -> None:
        """Test when service is found."""
        mock_info = MagicMock()
        mock_info.name = "Test._http._tcp.local."
        mock_info.type = "_http._tcp.local."
        mock_info.server = b"test.local"
        mock_info.port = 8080
        mock_info.addresses = [b"\xc0\xa8\x01\x64"]
        mock_info.properties = {}

        with patch("mcp_mdns.mcp._async_get_service_info") as mock_get_info:
            mock_get_info.return_value = mock_info
            result = await mdns_get_service_info(
                ServiceInfoInput(
                    service_type="_http._tcp",
                    service_name="Test._http._tcp.local.",
                    timeout=1.0,
                    response_format=ResponseFormat.JSON,
                )
            )
            assert "Test._http._tcp.local." in result
            assert "8080" in result


class TestSimpleServiceListener:
    """Tests for _SimpleServiceListener."""

    def test_add_service(self) -> None:
        """Test add_service method."""
        listener = _SimpleServiceListener()
        mock_zc = MagicMock()
        listener.add_service(mock_zc, "_http._tcp.local.", "Test._http._tcp.local.")
        assert "Test._http._tcp.local." in listener.services

    def test_remove_service(self) -> None:
        """Test remove_service method."""
        listener = _SimpleServiceListener()
        mock_zc = MagicMock()
        listener.add_service(mock_zc, "_http._tcp.local.", "Test._http._tcp.local.")
        listener.remove_service(mock_zc, "_http._tcp.local.", "Test._http._tcp.local.")
        assert len(listener.services) == 0

    def test_update_service(self) -> None:
        """Test update_service method."""
        listener = _SimpleServiceListener()
        mock_zc = MagicMock()
        listener.update_service(mock_zc, "_http._tcp.local.", "Test._http._tcp.local.")
        assert len(listener.services) == 0


class TestGetZeroconf:
    """Tests for get_zeroconf function."""

    def test_get_zeroconf_function_exists(self) -> None:
        """Test that get_zeroconf function exists and is callable."""
        assert callable(get_zeroconf)

    def test_close_zeroconf_function_exists(self) -> None:
        """Test that close_zeroconf function exists and is callable."""
        assert callable(close_zeroconf)
