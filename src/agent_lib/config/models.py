from typing import Optional, Dict, List, Any, Literal
from pydantic import BaseModel, Field


class CheckpointingConfig(BaseModel):
    enabled: bool = True
    type: Literal["memory", "sqlite", "postgres", "redis"] = "memory"
    location: Optional[str] = None
    retention_days: int = 30
    cleanup_interval_hours: int = 24
    compression_enabled: bool = False


class AgentConfigSection(BaseModel):
    timeout_seconds: int = Field(300, gt=0)
    max_recursion_steps: int = Field(25, gt=0)
    state_checkpointing: CheckpointingConfig
    cache_enabled: bool = True
    cache_ttl_seconds: int = Field(300, gt=0)


class MCPGatewayConfigSection(BaseModel):
    enabled: bool = True
    request_timeout_seconds: int = Field(30, gt=0)
    cache_tool_schemas: bool = True
    tool_schema_cache_ttl_seconds: int = Field(300, gt=0)
    max_retries: int = Field(3, ge=0)
    servers: Dict[str, Any] = Field(default_factory=dict)


class DockerConfigSection(BaseModel):
    enabled: bool = True
    socket_path: str = "/var/run/docker.sock"
    daemon_timeout_seconds: int = Field(30, gt=0)
    container_startup_timeout_seconds: int = Field(60, gt=0)
    enable_container_logging: bool = True
    default_resource_limits: Dict[str, Any] = Field(default_factory=dict)


class ObservabilityConfig(BaseModel):
    structured_logging_enabled: bool = True
    log_format: Literal["json", "text"] = "json"
    metrics_enabled: bool = True
    distributed_tracing_enabled: bool = False
    tracing_provider: Optional[str] = None


class APIConfigSection(BaseModel):
    port: int = Field(8000, ge=1, le=65535)
    host: str = "0.0.0.0"
    enable_docs: bool = True
    api_key_required: bool = False


class SecurityConfigSection(BaseModel):
    allowed_node_types: List[str] = Field(default_factory=list)
    resource_limits: Dict[str, Any] = Field(default_factory=dict)
    enable_audit_logging: bool = True


class AgentLibConfig(BaseModel):
    library_version: str = "1.0.0"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    debug_mode: bool = False

    agent: AgentConfigSection
    mcp_gateway: MCPGatewayConfigSection
    docker: DockerConfigSection
    observability: ObservabilityConfig
    api: APIConfigSection
    security: SecurityConfigSection
