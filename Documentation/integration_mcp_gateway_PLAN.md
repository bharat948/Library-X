# integration_mcp_gateway_PLAN.md

## Module Purpose
Provides high-level abstraction for Model Context Protocol (MCP) gateway integration. Enables agents to discover, invoke, and manage external tools and services through MCP servers running in Docker containers or remotely. Handles protocol normalization, message marshalling, authentication, and lifecycle management of MCP tool connections.

---

## Core Responsibilities

1. **MCP Server Lifecycle**
   - Discover and register MCP servers (local/remote)
   - Establish connections with authentication (OAuth 2.0, API keys)
   - Monitor server health and availability
   - Handle server reconnection with backoff
   - Graceful shutdown and resource cleanup

2. **Tool Discovery & Registry**
   - Query available tools from MCP servers dynamically
   - Cache tool schemas (with TTL)
   - Expose tool contracts to agents
   - Support versioning of tool interfaces
   - Handle tool namespace conflicts

3. **Message Protocol Handling**
   - Serialize/deserialize MCP protocol messages
   - Request validation against tool schemas
   - Response parsing and type conversion
   - Error mapping to standard exceptions
   - Protocol compliance validation

4. **Tool Execution & Invocation**
   - Execute tools with parameter validation
   - Timeout handling per tool invocation
   - Streaming output support
   - Error recovery and retry strategies
   - Result caching with cache-control headers

5. **Integration with Agents**
   - Expose tools as LangGraph nodes
   - Tool result injection into agent state
   - Fallback mechanisms for tool failures
   - Tool dependency tracking
   - Cost/token tracking per tool call

---

## Public API Interfaces

### **MCPServerConfig** (Data Model)
```
Purpose: Configuration for a single MCP server connection
Required Fields:
  - server_name: str (unique identifier)
  - server_type: Literal["docker", "remote", "local"]
  - description: str
  - endpoint: str (docker socket path, HTTP URL, or local command)
  - protocol_version: str = "2025-03-26"
  - authentication: Optional[AuthConfig]
    - type: Literal["oauth2", "api_key", "none"]
    - credentials: Dict (url, client_id, client_secret, etc.)
  - health_check_config: Optional[HealthCheckConfig]
    - interval_seconds: int = 30
    - timeout_seconds: int = 5
    - max_failures: int = 3
  - request_timeout_seconds: int = 30
  - max_retries: int = 3
  - retry_backoff_ms: int = 100
  - cache_ttl_seconds: int = 300
  - metadata: Dict (tags, version, custom properties)

Validation:
  - Endpoint must be valid format for server_type
  - Authentication credentials must match type
  - Timeouts must be positive integers
```

### **ToolSchema** (Data Model)
```
Purpose: Represents an MCP tool's interface contract
Fields:
  - tool_name: str
  - description: str
  - server_name: str (which MCP server provides it)
  - input_schema: Dict (JSON Schema)
    - type: "object"
    - properties: Dict[str, FieldSchema]
    - required: List[str]
  - output_schema: Dict (JSON Schema) or None
  - return_type: Literal["text", "binary", "structured", "streaming"]
  - cost_estimate: Optional[Dict]
    - tokens: int
    - api_calls: int
    - unit_cost: float
  - requires_authentication: bool
  - supported_formats: List[str]
  - metadata: Dict (examples, categories, rate_limits)

Methods:
  - validate_input(params: Dict) -> Tuple[bool, List[str]]
  - get_example_call() -> Dict
  - estimated_cost(params: Optional[Dict]) -> float
```

### **MCPGateway** (Main Class)
```
Purpose: Primary interface for MCP server integration

Methods:
  - __init__(config_path: Optional[str] = None)
    Initialize gateway with optional config file
  
  - register_server(config: MCPServerConfig) -> bool
    Register new MCP server connection
    Perform initial health check
    Return success status
  
  - unregister_server(server_name: str) -> bool
    Gracefully shutdown server connection
    Clear cached tools
    Return success
  
  - list_servers() -> List[ServerStatus]
    Return all registered servers and their status
  
  - get_server_status(server_name: str) -> ServerStatus
    Return detailed status of single server
    (connected, health, tools_count, last_error)
  
  - discover_tools(server_name: Optional[str] = None) -> List[ToolSchema]
    Query and cache all available tools
    If server_name is None, query all servers
    Return list of ToolSchema objects
  
  - get_tool(tool_name: str, server_name: Optional[str] = None) -> ToolSchema
    Get schema for specific tool
    Auto-discover if not cached
    Return ToolSchema or raise ToolNotFound
  
  - invoke_tool(
      tool_name: str,
      parameters: Dict,
      server_name: Optional[str] = None,
      timeout: Optional[int] = None
    ) -> ToolResult
    Execute tool with parameters
    Handle authentication, serialization, errors
    Return ToolResult with output/error
  
  - invoke_tool_streaming(
      tool_name: str,
      parameters: Dict,
      server_name: Optional[str] = None
    ) -> Iterator[Dict]
    Stream tool execution results
    Yield chunks as they arrive
  
  - validate_tool_input(
      tool_name: str,
      parameters: Dict
    ) -> Tuple[bool, List[str]]
    Validate parameters against tool schema
    Return validation status and error messages
  
  - batch_invoke_tools(
      requests: List[ToolRequest]
    ) -> List[ToolResult]
    Execute multiple tools in parallel
    Respect tool dependencies
    Return results in order
  
  - get_tool_categories() -> Dict[str, List[str]]
    Return tools grouped by category/server
  
  - refresh_tool_cache(server_name: Optional[str] = None)
    Force re-discovery of tools
    Clear cache and fetch fresh schemas
  
  - health_check(server_name: Optional[str] = None) -> Dict
    Check server connectivity and health
    Return detailed status report

Properties:
  - connected_servers: List[str]
  - total_tools_available: int
  - is_healthy: bool
  - last_error: Optional[str]
```

### **ToolResult** (Data Model)
```
Fields:
  - success: bool
  - tool_name: str
  - server_name: str
  - output: Any (tool result data)
  - error: Optional[Dict] (error_code, message, details)
  - execution_time_ms: float
  - metadata: Dict
    - tokens_used: int
    - cache_hit: bool
    - retries: int

Methods:
  - as_dict() -> Dict
  - as_text() -> str
  - is_error() -> bool
```

---

## Internal Architecture

### **Server Connection Layer**
```
ServerConnector:
  - Establishes connection to MCP server (HTTP, Docker socket, local)
  - Handles authentication (OAuth 2.0 with PKCE, API keys)
  - Manages connection state and pooling
  - Implements heartbeat/ping mechanism
  - Automatic reconnection with exponential backoff

ServerPool:
  - Maintains connections to multiple servers
  - Load balancing across servers with same tool
  - Connection health tracking
  - Cleanup of idle/dead connections
```

### **Protocol Handler Layer**
```
MCPProtocolHandler:
  - Serialize requests to MCP format
  - Deserialize responses from MCP format
  - Validate against MCP specification 2025-03-26
  - Handle MCP-specific error codes
  - Support streaming responses

MessageMarshaller:
  - Type conversion (Python <-> MCP JSON/binary)
  - Handle custom types (datetime, UUID, etc.)
  - Compression support for large payloads
  - Message signing/validation
```

### **Tool Discovery Layer**
```
ToolDiscovery:
  - Query "tools/list" on server
  - Parse tool definitions
  - Cache ToolSchema objects (TTL-based)
  - Detect schema changes (versioning)
  - Handle schema incompatibilities

ToolRegistry:
  - In-memory registry of all discovered tools
  - Support tool aliasing
  - Namespace management (server:tool_name)
  - Tool dependency graph
  - Usage statistics tracking
```

### **Execution Layer**
```
ToolExecutor:
  - Validate inputs before sending to server
  - Execute tool with timeout
  - Implement retry logic (exponential backoff)
  - Handle partial failures in batch operations
  - Cost tracking and reporting

ToolCache:
  - Cache tool results (with cache-control)
  - TTL-based eviction
  - Optional distributed cache (Redis)
  - Cache invalidation on tool schema changes
```

### **Error Handling & Recovery**
```
MCPErrorHandler:
  - Map MCP errors to standard exceptions
  - Automatic retry on transient errors (5xx, timeout)
  - Circuit breaker for failing servers
  - Fallback mechanisms (other servers with same tool)
  - Detailed error logging with context

ErrorRecovery:
  - Exponential backoff: 100ms, 200ms, 400ms, 800ms, 1600ms
  - Max retries: configurable per tool (default 3)
  - Timeout escalation: initial timeout → 2x on retry
```

---

## Integration Points with Agent

### **Tool as Node**
```
MCPToolNode:
  - Wraps tool invocation as LangGraph node
  - Input: state with parameters
  - Output: state with tool results
  - Error handling: returns error in state
  - Async execution support

ToolNodeFactory:
  - Dynamically creates nodes for discovered tools
  - Routes to correct MCP server
  - Parameter extraction from state
  - Result injection back into state
```

### **Structured Outputs**
```
Tools can declare expected output format:
  - JSON Schema for structured data
  - Markdown/HTML for text
  - Binary format (image, audio)
  
Agent can:
  - Use schema for validation
  - Parse output into state
  - Handle format conversions
```

---

## Configuration & Validation

### **Configuration Loading**
```
load_mcp_config(path: str) -> Dict[str, MCPServerConfig]
  - Supports YAML, JSON, TOML
  - Environment variable substitution
  - Schema validation
  - Return dict of server configs

validate_mcp_config(config: Dict) -> ValidationResult
  - Check server endpoints are reachable
  - Validate authentication credentials format
  - Return detailed report
```

---

## Error Handling

### **Exceptions**
```
MCPError (base)
  - ServerConnectionError
  - ServerUnhealthyError
  - ToolNotFoundError
  - InvalidToolParametersError
  - ToolExecutionError (with tool context)
  - TimeoutError
  - AuthenticationError
  - ProtocolError
  - MCPServerError (wrapped 4xx/5xx from server)
```

---

## Observability

### **Structured Logging**
```
Per connection:
  - server_name, action (connect, disconnect, health_check)
  - status, latency_ms, error (if any)

Per tool invocation:
  - tool_name, server_name, parameters (sanitized)
  - result (success/error), execution_time_ms
  - tokens_used, cache_hit

Per batch operation:
  - total_tools, success_count, error_count
  - total_execution_time_ms
```

### **Metrics**
```
- tool_invocation_count (per tool)
- tool_execution_time_ms (p50, p95, p99)
- tool_error_rate (%)
- server_health_status
- cache_hit_rate (%)
- connection_uptime (%)
```

---

## Testing & Mocking

### **Mock MCP Server**
```
MockMCPServer:
  - Simulates MCP server responses
  - Configurable tool list
  - Customizable response latency
  - Failure injection for testing
  - Request/response recording
```

---

## Performance Considerations

1. **Connection Pooling**: Reuse TCP connections to servers
2. **Tool Caching**: Cache tool schemas (not results by default)
3. **Batch Operations**: Group parallel tool calls
4. **Circuit Breaker**: Stop calling failing servers immediately
5. **Request Compression**: For large payloads
6. **Streaming**: Stream large results instead of buffering

---

## Dependencies

- `httpx` (>=0.25): Async HTTP client for remote servers
- `docker` (>=6.0): Docker SDK for container management
- `pydantic` (>=2.0): Schema validation
- `python-json-logger`: Structured logging
- Optional: `redis` (for distributed tool result caching)

---

## Success Criteria

✓ MCP server registration in <500ms  
✓ Tool discovery and caching on first call  
✓ Tool invocation with full error handling  
✓ Support for both local and remote servers  
✓ Automatic authentication handling  
✓ Comprehensive error messages  
✓ Structured logging at all touch points  
✓ 100ms p99 latency for cached tools  
