# api_PLAN.md

## Module Purpose
Provides programmatic and HTTP REST API interfaces for the library. Exposes agent management, execution, monitoring, and tool discovery capabilities. Designed for easy integration into web applications, microservices, and deployment pipelines. Supports both synchronous and asynchronous operations with streaming capabilities.

---

## Core Responsibilities

1. **Agent Lifecycle API**
   - Create agents from configurations
   - Update agent definitions
   - Deploy and undeploy agents
   - Query agent status and metadata

2. **Agent Execution API**
   - Invoke agents with input state
   - Stream execution results
   - Handle interrupts (human-in-the-loop)
   - Resume interrupted executions

3. **Tool Discovery & Management**
   - List available tools from MCP servers
   - Get tool schema details
   - Validate tool parameters
   - Query tool costs and metrics

4. **Monitoring & Introspection**
   - Query execution history
   - Get agent metrics and performance stats
   - View container logs and status
   - Export debug traces

5. **API Security & Authentication**
   - API key authentication
   - Role-based access control
   - Request rate limiting
   - Audit logging

---

## Public API Interfaces

### **AgentAPIServer** (Main Class)
```
Purpose: HTTP REST API server for agent management

Methods:
  - __init__(
      host: str = "0.0.0.0",
      port: int = 8000,
      config: Optional[APIConfig] = None
    )
    Initialize REST API server
  
  - start(debug: bool = False)
    Start the server
    If debug=True, enable auto-reload
  
  - stop()
    Gracefully stop the server
  
  - run()
    Run server (blocking)

Properties:
  - base_url: str
  - is_running: bool
  - app: FastAPI
```

### **REST Endpoints**

#### **Agent Management**
```
POST /agents
  Create new agent
  Body: {config: AgentConfig}
  Response: {id: str, status: str}

GET /agents
  List all agents
  Query params: status, tags
  Response: List[AgentMetadata]

GET /agents/{agent_id}
  Get agent details
  Response: AgentMetadata

PATCH /agents/{agent_id}
  Update agent config
  Body: {config_updates: Dict}
  Response: {success: bool}

DELETE /agents/{agent_id}
  Delete agent
  Response: {success: bool}

GET /agents/{agent_id}/graph
  Get agent graph visualization
  Response: {mermaid: str, graph_json: Dict}
```

#### **Agent Execution**
```
POST /agents/{agent_id}/invoke
  Execute agent (blocking)
  Body: {input_state: Dict, config: Optional[RunnableConfig]}
  Response: {output_state: Dict, execution_time_ms: float}

POST /agents/{agent_id}/stream
  Execute agent with streaming results
  Body: {input_state: Dict, stream_mode: str = "values"}
  Response: Server-Sent Events (SSE)
    Event format: {step: int, data: Dict, ...}

POST /agents/{agent_id}/interrupt
  Interrupt running execution
  Body: {thread_id: str, reason: Optional[str]}
  Response: {success: bool}

POST /agents/{agent_id}/resume
  Resume interrupted execution
  Body: {thread_id: str, user_input: Dict}
  Response: {output_state: Dict} or SSE stream

GET /agents/{agent_id}/executions
  List execution history
  Query params: status, limit, offset
  Response: List[ExecutionMetadata]

GET /agents/{agent_id}/executions/{exec_id}
  Get execution details and trace
  Response: ExecutionDetails

GET /agents/{agent_id}/state/{thread_id}
  Get current state for thread
  Response: {state: Dict, checkpoint_number: int}
```

#### **Tool Discovery**
```
GET /tools
  List all available tools
  Query params: server_name, category, tags
  Response: List[ToolSchema]

GET /tools/{tool_name}
  Get tool schema details
  Query params: server_name (optional, disambiguate)
  Response: ToolSchema

POST /tools/{tool_name}/validate
  Validate tool parameters
  Body: {parameters: Dict}
  Response: {valid: bool, errors: List[str]}

POST /tools/{tool_name}/invoke
  Execute tool directly (bypass agent)
  Body: {parameters: Dict}
  Response: ToolResult

GET /servers
  List MCP servers and status
  Response: List[ServerStatus]

GET /servers/{server_name}
  Get server status details
  Response: ServerStatus
```

#### **Monitoring**
```
GET /health
  Server health check
  Response: {status: str, timestamp: datetime}

GET /metrics
  Export metrics (Prometheus format)
  Response: Prometheus text format

GET /agents/{agent_id}/metrics
  Get agent-specific metrics
  Response: {execution_count, avg_time_ms, error_rate, ...}

GET /logs
  Stream application logs
  Query params: level, limit
  Response: SSE or paginated list

GET /containers
  List Docker containers
  Response: List[ContainerStatus]

GET /containers/{container_name}/logs
  Stream container logs
  Response: SSE
```

#### **System**
```
GET /config
  Get current configuration (sanitized)
  Response: AgentLibConfig (secrets masked)

GET /version
  Get library version
  Response: {version: str, git_sha: str}

POST /reload
  Reload configuration
  Response: {success: bool}
```

---

## Programmatic API (Python SDK)

### **PythonSDK** (High-Level Interface)
```
Purpose: Native Python API for library operations

Usage:
  from agent_lib import AgentLibrary
  
  lib = AgentLibrary(config_path="config.yaml")
  agent = lib.create_agent("my_agent", config)
  result = agent.invoke({"input": "data"})
```

### **AgentLibrary** (Main Class)
```
Methods:
  - __init__(config_path: Optional[str] = None)
    Initialize library
  
  - create_agent(name: str, config: AgentConfig) -> Agent
    Create new agent
  
  - get_agent(name: str) -> Agent
    Retrieve existing agent
  
  - list_agents(filters: Optional[Dict] = None) -> List[Agent]
    List agents
  
  - delete_agent(name: str) -> bool
    Delete agent
  
  - get_mcp_gateway() -> MCPGateway
    Get MCP gateway instance
  
  - get_docker_manager() -> DockerManager
    Get Docker manager instance
  
  - get_config() -> AgentLibConfig
    Get current configuration
  
  - shutdown()
    Cleanup and shutdown

Properties:
  - agents: Dict[str, Agent]
  - is_healthy: bool
  - version: str
```

---

## Streaming & Real-time Updates

### **Server-Sent Events (SSE)**
```
Event types for /agents/{agent_id}/stream:

node_started
  {step: 1, node_name: "node_a", timestamp: datetime}

node_completed
  {step: 1, node_name: "node_a", output: {}, duration_ms: 100}

node_error
  {step: 1, node_name: "node_a", error: str}

state_updated
  {step: 1, state: Dict}

execution_completed
  {final_state: Dict, total_steps: 5, duration_ms: 1000}

execution_interrupted
  {reason: str, thread_id: str}

Clients can filter by event type and process streaming results
```

---

## Request/Response Examples

### **Create Agent**
```
POST /agents
Content-Type: application/json

{
  "name": "customer_support_agent",
  "config": {
    "agent_name": "customer_support",
    "description": "Handles customer support queries",
    "state_schema": {...},
    "nodes": [...],
    "edges": [...]
  }
}

Response 201:
{
  "id": "agent_123",
  "name": "customer_support_agent",
  "status": "ready",
  "created_at": "2025-10-30T21:15:00Z"
}
```

### **Stream Agent Execution**
```
POST /agents/agent_123/stream
Content-Type: application/json

{
  "input_state": {"user_query": "What is my order status?"},
  "stream_mode": "values"
}

Response 200 (SSE):
data: {"type": "node_started", "node_name": "analyze_query", "step": 1}
data: {"type": "state_updated", "state": {...}}
data: {"type": "node_completed", "node_name": "analyze_query", "duration_ms": 250}
...
data: {"type": "execution_completed", "final_state": {...}}
```

---

## Error Handling & Status Codes

### **HTTP Status Codes**
```
200 OK - Successful request
201 Created - Resource created
400 Bad Request - Invalid parameters
401 Unauthorized - Authentication failed
403 Forbidden - Access denied
404 Not Found - Resource not found
409 Conflict - Resource conflict (e.g., agent already exists)
429 Too Many Requests - Rate limit exceeded
500 Internal Server Error - Server error
503 Service Unavailable - Service offline
```

### **Error Response Format**
```
{
  "error": {
    "code": "INVALID_PARAMETERS",
    "message": "User query is required",
    "details": {
      "field": "input_state.user_query",
      "reason": "Required field missing"
    },
    "request_id": "req_12345"
  }
}
```

---

## Authentication & Authorization

### **API Key Authentication**
```
Header: Authorization: Bearer sk_live_...

Per-key permissions:
- agents:read, agents:write, agents:delete
- tools:read, tools:invoke
- admin:*

Rate limits per key:
- Default: 100 requests/minute
- Premium: 1000 requests/minute
```

---

## Rate Limiting

```
Sliding window rate limiting:
- Global: 10,000 requests/hour
- Per IP: 1,000 requests/hour (if not authenticated)
- Per API key: configurable

Headers:
- X-RateLimit-Limit
- X-RateLimit-Remaining
- X-RateLimit-Reset
```

---

## Observability & Logging

### **Request/Response Logging**
```
Per request:
  - method, path, status_code
  - request_id, user_id
  - duration_ms
  - error (if any)

Sensitive data masking:
  - API keys truncated
  - Secrets replaced with ***
  - User inputs truncated if > 1000 chars
```

---

## API Documentation

### **OpenAPI/Swagger**
```
Automatic generation from code:
- GET /docs -> Interactive Swagger UI
- GET /redoc -> ReDoc documentation
- GET/openapi.json -> OpenAPI spec
```

---

## Async Support

```
All endpoints support async execution:
- Blocking endpoints: wait for completion
- Streaming endpoints: SSE for real-time updates
- Long-running operations: return job_id for polling

Example (polling):
POST /agents/agent_123/invoke-async
Response: {job_id: "job_456", status_url: "/jobs/job_456"}

GET /jobs/job_456
Response: {status: "running", progress: 0.75}
```

---

## CORS & Web Integration

```
CORS configuration:
- Allow-Origin: configurable
- Allow-Methods: GET, POST, PATCH, DELETE
- Allow-Headers: Content-Type, Authorization
- Max-Age: 3600
```

---

## Dependencies

- `fastapi` (>=0.100): REST API framework
- `uvicorn` (>=0.24): ASGI server
- `pydantic` (>=2.0): Request/response validation
- Optional: `python-json-logger`: Structured logging

---

## Success Criteria

✓ Full REST API for agent management  
✓ Real-time streaming with SSE  
✓ Complete request validation  
✓ Comprehensive error handling  
✓ Rate limiting and authentication  
✓ OpenAPI documentation  
✓ Request/response logging  
✓ 100% endpoint test coverage  
