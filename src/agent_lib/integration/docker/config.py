from typing import Literal, Dict, Any, Optional
from pydantic import BaseModel, Field


class ResourceLimits(BaseModel):
    memory_mb: int = Field(..., gt=0)
    cpus: float = Field(..., gt=0)
    swap_mb: Optional[int] = None


class VolumeMount(BaseModel):
    source: str = Field(..., min_length=1)
    target: str = Field(..., min_length=1)
    mode: Literal["rw", "ro"] = "rw"


class HealthCheckConfig(BaseModel):
    type: Literal["http", "tcp", "exec", "none"] = "none"
    endpoint: Optional[str] = None
    interval_seconds: int = Field(30, gt=0)
    timeout_seconds: int = Field(5, gt=0)
    retries: int = Field(3, ge=0)
    startup_delay_seconds: int = Field(0, ge=0)


class DockerContainerConfig(BaseModel):
    container_name: str = Field(..., min_length=1)
    image: str = Field(..., min_length=1)
    image_pull_policy: Literal["always", "if_not_present", "never"] = "if_not_present"
    port_mappings: Dict[int, int] = Field(default_factory=dict)
    environment_vars: Dict[str, str] = Field(default_factory=dict)
    volumes: list[VolumeMount] = Field(default_factory=list)
    resource_limits: ResourceLimits
    health_check: HealthCheckConfig = Field(default_factory=HealthCheckConfig)
    restart_policy: Literal["no", "always", "on_failure", "unless_stopped"] = "on_failure"
    restart_max_attempts: Optional[int] = Field(None, ge=0)
    network: str = Field("bridge", min_length=1)
    privileged: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ContainerLifecycleConfig(BaseModel):
    startup_timeout_seconds: int = Field(60, gt=0)
    startup_retries: int = Field(3, ge=0)
    graceful_shutdown_timeout_seconds: int = Field(30, gt=0)
    force_kill_timeout_seconds: int = Field(10, gt=0)
    max_restart_attempts: int = Field(5, ge=0)
    restart_backoff_base_ms: int = Field(1000, ge=0)
    health_check_interval_seconds: int = Field(30, gt=0)
