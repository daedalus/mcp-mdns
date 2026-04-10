"""Input models for mDNS MCP server."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ResponseFormat(StrEnum):
    """Output format for tool responses."""

    MARKDOWN = "markdown"
    JSON = "json"


DEFAULT_TIMEOUT = 5.0
DEFAULT_TIMEOUT_LONG = 10.0


class ServiceTypeInput(BaseModel):
    """Input model for listing service types."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    timeout: float | None = Field(
        default=DEFAULT_TIMEOUT,
        description="Timeout in seconds for the query",
        gt=0,
        le=60,
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable",
    )


class BrowseServicesInput(BaseModel):
    """Input model for browsing services."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    service_type: str = Field(
        ...,
        description="Service type to browse (e.g., '_http._tcp', '_printer._tcp', '_airplay._tcp'). Must include the transport protocol (tcp or udp).",
        min_length=1,
        max_length=200,
    )
    timeout: float | None = Field(
        default=DEFAULT_TIMEOUT,
        description="Timeout in seconds for the query",
        gt=0,
        le=60,
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable",
    )

    @field_validator("service_type")
    @classmethod
    def validate_service_type(cls, v: str) -> str:
        v = v.strip()
        if not v.endswith("."):
            v = v + "."
        return v


class ServiceInfoInput(BaseModel):
    """Input model for getting service info."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    service_type: str = Field(
        ...,
        description="Service type (e.g., '_http._tcp.local.')",
        min_length=1,
        max_length=200,
    )
    service_name: str = Field(
        ...,
        description="Full service name (e.g., 'My Service._http._tcp.local.')",
        min_length=1,
        max_length=500,
    )
    timeout: float | None = Field(
        default=DEFAULT_TIMEOUT_LONG,
        description="Timeout in seconds for the query",
        gt=0,
        le=60,
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable",
    )

    @field_validator("service_type", "service_name")
    @classmethod
    def validate_names(cls, v: str) -> str:
        v = v.strip()
        if v and not v.endswith("."):
            v = v + "."
        return v


class ResolveHostnameInput(BaseModel):
    """Input model for resolving hostname."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    hostname: str = Field(
        ...,
        description="Hostname to resolve (e.g., 'mydevice.local')",
        min_length=1,
        max_length=255,
    )
    timeout: float | None = Field(
        default=DEFAULT_TIMEOUT,
        description="Timeout in seconds for the query",
        gt=0,
        le=60,
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' for human-readable or 'json' for machine-readable",
    )

    @field_validator("hostname")
    @classmethod
    def validate_hostname(cls, v: str) -> str:
        v = v.strip().lower()
        if not v.endswith(".local."):
            if not v.endswith(".local"):
                v = v + ".local"
        return v


class RegisterServiceInput(BaseModel):
    """Input model for registering a service."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    name: str = Field(
        ...,
        description="Service name (e.g., 'My HTTP Service')",
        min_length=1,
        max_length=200,
    )
    service_type: str = Field(
        ...,
        description="Service type (e.g., '_http._tcp')",
        min_length=1,
        max_length=100,
    )
    port: int = Field(..., description="Port number", ge=1, le=65535)
    host: str | None = Field(
        default=None, description="Host to register (default: local machine's IP)"
    )
    text_records: dict[str, str] | None = Field(
        default=None, description="TXT record key-value pairs"
    )


class UnregisterServiceInput(BaseModel):
    """Input model for unregistering a service."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    service_name: str = Field(
        ..., description="Service name to unregister", min_length=1, max_length=500
    )
