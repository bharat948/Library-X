# integration_docker_PLAN.md

## Module Purpose
Manages Docker container lifecycle and orchestration for MCP gateway servers. Handles container creation, execution, health monitoring, networking, resource limits, and cleanup. Provides a bridge between the library's tool execution system and containerized MCP servers running in Docker environments.

---

## Core Responsibilities

1. **Container Lifecycle Management**
   - Create and start Docker containers for MCP servers
   - Monitor container health and status
   - Restart failed containers with backoff
   - Gracefully stop and remove containers
   - Handle container resource limits and allocation

2. **Docker Socket & Daemon Integration**
   - Connect to Docker daemon (local or remote)
   - Manage socket-based communication
   - Handle Docker API version negotiation
   - Connection pooling and lifecycle

3. **Networking & Port Mapping**
   - Configure port mappings for MCP gateway servers
   - Support bridge and custom networks
   - DNS resolution for container names
   - Inter-container communication setup

4. **Image Management**
   - Pull and cache Docker images
   - Version pinning for reproducibility
   - Image authentication (Docker Hub, private registries)
   - Image cleanup and garbage collection

5. **Logging & Monitoring**
   - Capture container logs
   - Stream logs to observability system
   - Health check endpoint monitoring
   - Resource usage tracking (CPU, memory, network)

6. **Configuration & Secrets**
   - Pass environment variables to containers
   - Mount config files and secrets
   - Secret management integration
   - Volume mounting for persistence

---

## Public API Interfaces

### **DockerContainerConfig** (Data Model)
```
Purpose: Configuration for Docker container running MCP server
Required Fields:
  - container_name: str (unique identifier)
  - image: str (format: registry/image:tag)
  - image_pull_policy: Literal["always", "if_not_present", "never"] = "if_not_present"
  - port_mappings: Dict[int, int] (container_port -> host_port)
  - environment_vars: Dict[str, str]
  - volumes: List[VolumeMount]
    - source: str (host path or named volume)
    - target: str (container path)
    - mode: Literal["rw", "ro"] = "rw"
  - resource_limits: ResourceLimits
    - memory_mb: int
    - cpus: float
    - swap_mb: Optional[int]
  - health_check: Optional[HealthCheckConfig]
    - type: Literal["http", "tcp", "exec", "none"]
    - endpoint: str or command
    - interval_seconds: int = 30
    - timeout_seconds: int = 5
    - retries: int = 3
    - startup_delay_seconds: int = 0
  - restart_policy: Literal["no", "always", "on_failure", "unless_stopped"]
  - restart_max_attempts: Optional[int]
  - network: str (name or "bridge", "host")
  - privileged: bool = False
  - metadata: Dict

Validation:
  - Container name must be unique within library instance
  - Image must be valid reference (can be validated by docker daemon)
  - Port mappings must have available ports on host
  - Resource limits must be positive
  - Health check config must be valid for type
```

### **ContainerLifecycleConfig** (Data Model)
```
Purpose: Configuration for container startup and shutdown behavior
Fields:
  - startup_timeout_seconds: int = 60
  - startup_retries: int = 3
  - graceful_shutdown_timeout_seconds: int = 30
  - force_kill_timeout_seconds: int = 10
  - max_restart_attempts: int = 5
  - restart_backoff_base_ms: int = 1000
  - health_check_interval_seconds: int = 30
```

### **DockerManager** (Main Class)
```
Purpose: Primary interface for Docker container management

Methods:
  - __init__(docker_socket: Optional[str] = None, config: Optional[DockerManagerConfig] = None)
    Initialize Docker client
    Connect to daemon (local or remote)
    Verify connectivity
  
  - create_container(config: DockerContainerConfig) -> Container
    Pull image if needed
    Create container with specified config
    Return Container object (not started)
  
  - start_container(container_name: str) -> bool
    Start previously created container
    Wait for health check to pass
    Return success status
  
  - create_and_start_container(config: DockerContainerConfig) -> Container
    Combined create + start operation
    Return started Container object
  
  - stop_container(container_name: str, timeout_seconds: Optional[int] = None) -> bool
    Send SIGTERM to container
    Wait for graceful shutdown
    Force kill if timeout exceeded
    Return success
  
  - remove_container(container_name: str, force: bool = False) -> bool
    Stop container if running
    Remove container and associated volumes
    Return success
  
  - restart_container(container_name: str) -> bool
    Restart container gracefully
    Wait for health check
    Return success
  
  - get_container(container_name: str) -> Container
    Retrieve container by name
    Return Container object or raise ContainerNotFound
  
  - list_containers(filters: Optional[Dict] = None) -> List[Container]
    List all containers managed by this library
    Optional filtering by status, label, etc.
    Return Container objects
  
  - get_container_status(container_name: str) -> ContainerStatus
    Get current container status and metadata
    (state, health, ports, resources)
  
  - get_container_logs(
      container_name: str,
      since: Optional[datetime] = None,
      follow: bool = False
    ) -> Union[str, Iterator[str]]
    Retrieve container logs
    If follow=True, stream logs
    Return logs (or stream)
  
  - execute_command_in_container(
      container_name: str,
      command: List[str],
      timeout_seconds: Optional[int] = None
    ) -> Dict
    Execute command inside running container
    Return {exit_code, stdout, stderr}
  
  - pull_image(image: str, auth: Optional[Dict] = None) -> bool
    Pull Docker image from registry
    Handle authentication for private registries
    Return success
  
  - check_container_health(container_name: str) -> bool
    Run health check on container
    Return True if healthy
  
  - get_container_stats(container_name: str) -> ContainerStats
    Get current CPU, memory, network stats
    Return statistics
  
  - cleanup_containers(older_than_hours: int = 24) -> int
    Remove stopped containers older than specified time
    Return count of removed containers
  
  - validate_docker_connectivity() -> bool
    Verify Docker daemon is accessible
    Return connectivity status

Properties:
  - daemon_info: Dict (version, OS, container count)
  - managed_containers: List[str] (names of managed containers)
  - is_connected: bool
```

### **Container** (Data Model)
```
Purpose: Represents a managed Docker container
Properties:
  - name: str
  - image: str
  - state: Literal["created", "running", "paused", "restarting", "exited", "removing", "dead"]
  - container_id: str (short form)
  - created_at: datetime
  - started_at: Optional[datetime]
  - status_message: str
  - health_status: Optional[Literal["starting", "healthy", "unhealthy"]]
  - port_mappings: Dict[int, int]
  - exposed_urls: Dict[str, str] (friendly names -> URLs)
  - resource_usage: ContainerStats

Methods:
  - is_healthy() -> bool
  - is_running() -> bool
  - wait_for_health(timeout_seconds: int = 60) -> bool
  - get_logs() -> str
  - get_stats() -> ContainerStats
```

### **ContainerStatus** (Data Model)
```
Fields:
  - container_name: str
  - state: str
  - health: Literal["starting", "healthy", "unhealthy", "unknown"]
  - uptime_seconds: float
  - port_mappings: Dict[int, int]
  - network_info: Dict (IP, gateway, etc.)
  - resource_usage: Optional[Dict]
  - error_message: Optional[str]
  - last_status_check: datetime
```

---

## Internal Architecture

### **Docker Client Wrapper**
```
DockerClientWrapper:
  - Encapsulates Docker SDK client
  - Handles connection retries
  - API version negotiation
  - Error translation to library exceptions
  - Connection pooling and lifecycle

DockerSocketManager:
  - Manages Docker socket connections
  - Supports Unix socket and TCP socket
  - Remote Docker daemon support
  - Connection state tracking
```

### **Container Lifecycle Engine**
```
ContainerLifecycleEngine:
  - Orchestrates container startup sequence
  - Implements startup timeout and retries
  - Health check polling
  - Graceful shutdown sequence
  - Restart logic with exponential backoff

HealthCheckExecutor:
  - Execute HTTP health checks (GET endpoint)
  - Execute TCP health checks (port connectivity)
  - Execute custom health check commands
  - Timeout handling
  - Retry logic per health check config
```

### **Image Management**
```
ImageManager:
  - Pull images from registries
  - Cache image pull results (TTL-based)
  - Handle registry authentication
  - Verify image compatibility
  - Image cleanup and GC
```

### **Container Networking**
```
NetworkConfigurator:
  - Configure port mappings
  - Setup custom networks
  - DNS configuration
  - Network policy enforcement
  - Container IP/gateway tracking
```

### **Monitoring & Logging**
```
ContainerMonitor:
  - Poll container stats (CPU, memory)
  - Detect state changes (e.g., crash)
  - Alert on health check failures
  - Log streaming to observability backend

ContainerLogger:
  - Stream container logs (stdout/stderr)
  - Log rotation and retention
  - Log parsing for errors
  - Integration with library logging system
```

---

## Configuration & Integration

### **Docker Socket Configuration**
```
Support multiple connection methods:
1. Unix socket: /var/run/docker.sock (local Linux)
2. TCP socket: tcp://localhost:2375 (remote)
3. Environment variable: DOCKER_HOST
4. Docker context: use current Docker CLI context

Detection priority:
  1. Explicit config parameter
  2. Environment variables (DOCKER_HOST, DOCKER_SOCKET)
  3. Default Unix socket
  4. Remote daemon URL
```

### **Container Initialization**
```
Startup sequence:
1. Pull image (if needed)
2. Create container with config
3. Configure volumes, ports, env vars
4. Start container
5. Wait for health check (with timeout + retries)
6. Expose container URLs/ports
7. Return Container handle

Shutdown sequence:
1. Send SIGTERM
2. Wait for graceful shutdown (timeout)
3. Send SIGKILL if timeout exceeded
4. Wait for exit
5. Remove container
6. Remove associated volumes (optional)
7. Return success status
```

---

## Error Handling

### **Exceptions**
```
DockerError (base)
  - DockerDaemonError (connectivity issues)
  - ImagePullError (image not found or auth failure)
  - ContainerCreationError
  - ContainerStartError (health check timeout)
  - ContainerExecutionError
  - ContainerNotFound
  - NetworkConfigError
  - PortAllocationError
  - ResourceLimitError
  - HealthCheckError
```

### **Recovery Strategies**
```
1. Startup Failure: Retry with exponential backoff (configurable)
2. Health Check Failure: Restart container (max 5 attempts)
3. Docker Daemon Unavailable: Retry connection with backoff
4. Port Conflict: Fail fast with clear error message
5. Image Pull Failure: Retry with backoff for transient errors
```

---

## Performance & Resource Management

### **Container Resource Limits**
```
- Memory: Configurable, recommended 512MB-2GB per container
- CPU: Configurable, recommended 0.5-2 CPUs per container
- Swap: Optional, configurable
- Network: No explicit limit (OS-level limits apply)
```

### **Startup Optimization**
```
- Image caching: Don't pull if already exists
- Health check optimization: Start checking immediately
- Parallel startup: Start multiple containers concurrently
- Port conflict detection: Fail fast during config validation
```

---

## Testing & Mocking

### **Mock Docker Manager**
```
MockDockerManager:
  - Simulates Docker operations
  - Configurable container lifecycle
  - Failure injection (port conflicts, health check failures)
  - No real Docker daemon required
  - Request/response recording
```

---

## Observability

### **Structured Logging**
```
Per container lifecycle event:
  - container_name, action (create, start, stop, health_check)
  - status, duration_ms, error (if any)

Per resource event:
  - container_name, cpu_percent, memory_mb, network_io_bytes
  - timestamp, threshold_exceeded (if any)
```

### **Metrics**
```
- container_startup_time_ms (p50, p95, p99)
- container_health_check_duration_ms
- container_uptime_seconds (per container)
- resource_usage_cpu_percent (per container)
- resource_usage_memory_mb (per container)
- port_allocation_conflicts (count)
```

---

## Dependencies

- `docker` (>=6.0): Docker SDK for Python
- `requests` (>=2.28): HTTP client for Docker daemon communication
- `python-json-logger`: Structured logging

---

## Success Criteria

✓ Container startup in <30 seconds  
✓ Health check verification working  
✓ Port mapping and network config  
✓ Log streaming from containers  
✓ Resource usage tracking  
✓ Graceful shutdown sequences  
✓ Clear error messages with remediation  
✓ Mock Docker manager for testing  
