from typing import Literal, Dict, Any, Optional
from pydantic import BaseModel, Field


class AuthConfig(BaseModel):
    type: Literal["oauth2", "api_key", "none"] = "none"
    credentials: Dict[str, Any] = Field(default_factory=dict)


class HealthCheckConfig(BaseModel):
    interval_seconds: int = Field(30, gt=0)
    timeout_seconds: int = Field(5, gt=0)
    max_failures: int = Field(3, ge=0)


class MCPServerConfig(BaseModel):
    """
    Configuration for a single MCP server connection.
    """
    server_name: str = Field(..., min_length=1)
    server_type: Literal["docker", "remote", "local"] = "remote"
    description: Optional[str] = None
    endpoint: str = Field(..., min_length=1)
    protocol_version: str = Field("2025-03-26")
    authentication: AuthConfig = Field(default_factory=AuthConfig)
    health_check_config: HealthCheckConfig = Field(default_factory=HealthCheckConfig)
    request_timeout_seconds: int = Field(30, gt=0)
    max_retries: int = Field(3, ge=0)
    retry_backoff_ms: int = Field(100, ge=0)
    cache_ttl_seconds: int = Field(300, ge=0)
    metadata: Dict[str, Any] = Field(default_factory=dict)
