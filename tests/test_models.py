"""Tests for mDNS MCP server models."""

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


class TestServiceTypeInput:
    """Tests for ServiceTypeInput model."""

    def test_default_values(self) -> None:
        """Test default timeout and response format."""
        params = ServiceTypeInput()
        assert params.timeout == 5.0
        assert params.response_format == ResponseFormat.MARKDOWN

    def test_custom_timeout(self) -> None:
        """Test custom timeout value."""
        params = ServiceTypeInput(timeout=10.0)
        assert params.timeout == 10.0

    def test_timeout_too_large(self) -> None:
        """Test timeout exceeding maximum."""
        with pytest.raises(ValueError):
            ServiceTypeInput(timeout=100.0)

    def test_timeout_too_small(self) -> None:
        """Test timeout below minimum."""
        with pytest.raises(ValueError):
            ServiceTypeInput(timeout=0.0)


class TestBrowseServicesInput:
    """Tests for BrowseServicesInput model."""

    def test_valid_service_type(self) -> None:
        """Test valid service type."""
        params = BrowseServicesInput(service_type="_http._tcp")
        assert params.service_type == "_http._tcp."

    def test_service_type_with_trailing_dot(self) -> None:
        """Test service type already has trailing dot."""
        params = BrowseServicesInput(service_type="_http._tcp.")
        assert params.service_type == "_http._tcp."

    def test_empty_service_type(self) -> None:
        """Test empty service type raises error."""
        with pytest.raises(ValueError):
            BrowseServicesInput(service_type="")

    def test_custom_timeout(self) -> None:
        """Test custom timeout."""
        params = BrowseServicesInput(service_type="_http._tcp", timeout=15.0)
        assert params.timeout == 15.0


class TestServiceInfoInput:
    """Tests for ServiceInfoInput model."""

    def test_valid_inputs(self) -> None:
        """Test valid service type and name."""
        params = ServiceInfoInput(
            service_type="_http._tcp", service_name="My Service._http._tcp"
        )
        assert params.service_type == "_http._tcp."
        assert params.service_name == "My Service._http._tcp."

    def test_adds_trailing_dots(self) -> None:
        """Test trailing dots are added."""
        params = ServiceInfoInput(
            service_type="_http._tcp.local", service_name="test._http._tcp.local"
        )
        assert params.service_type == "_http._tcp.local."
        assert params.service_name == "test._http._tcp.local."


class TestResolveHostnameInput:
    """Tests for ResolveHostnameInput model."""

    def test_hostname_without_local(self) -> None:
        """Test .local is appended if missing."""
        params = ResolveHostnameInput(hostname="mydevice")
        assert params.hostname == "mydevice.local."

    def test_hostname_with_local(self) -> None:
        """Test hostname with .local."""
        params = ResolveHostnameInput(hostname="mydevice.local")
        assert params.hostname == "mydevice.local."

    def test_hostname_lowercase(self) -> None:
        """Test hostname is lowercased."""
        params = ResolveHostnameInput(hostname="MyDevice.LOCAL")
        assert params.hostname == "mydevice.local."

    def test_empty_hostname(self) -> None:
        """Test empty hostname raises error."""
        with pytest.raises(ValueError):
            ResolveHostnameInput(hostname="")


class TestRegisterServiceInput:
    """Tests for RegisterServiceInput model."""

    def test_valid_registration(self) -> None:
        """Test valid registration inputs."""
        params = RegisterServiceInput(
            name="My Service", service_type="_http._tcp", port=8080
        )
        assert params.name == "My Service"
        assert params.service_type == "_http._tcp"
        assert params.port == 8080

    def test_invalid_port_too_low(self) -> None:
        """Test port below minimum."""
        with pytest.raises(ValueError):
            RegisterServiceInput(name="Test", service_type="_http._tcp", port=0)

    def test_invalid_port_too_high(self) -> None:
        """Test port above maximum."""
        with pytest.raises(ValueError):
            RegisterServiceInput(name="Test", service_type="_http._tcp", port=70000)

    def test_text_records(self) -> None:
        """Test optional text records."""
        params = RegisterServiceInput(
            name="Test",
            service_type="_http._tcp",
            port=8080,
            text_records={"path": "/", "version": "1.0"},
        )
        assert params.text_records == {"path": "/", "version": "1.0"}


class TestUnregisterServiceInput:
    """Tests for UnregisterServiceInput model."""

    def test_valid_service_name(self) -> None:
        """Test valid service name."""
        params = UnregisterServiceInput(service_name="MyService._http._tcp.local.")
        assert params.service_name == "MyService._http._tcp.local."

    def test_service_name_without_trailing_dot(self) -> None:
        """Test trailing dot is added."""
        params = UnregisterServiceInput(service_name="MyService._http._tcp")
        assert params.service_name == "MyService._http._tcp."

    def test_empty_service_name(self) -> None:
        """Test empty service name raises error."""
        with pytest.raises(ValueError):
            UnregisterServiceInput(service_name="")
