# LIBRARY_ARCHITECTURE_OVERVIEW.md

# Comprehensive Architecture for Agent Library with LangGraph & Docker MCP Gateway

## Executive Summary

This document provides a complete system design for building a **highly efficient and effective library** that creates agents with configuration using LangGraph and provides MCP (Model Context Protocol) integration with Docker MCP Gateway.

The library is designed as a **modular, production-grade system** with clear separation of concerns, comprehensive error handling, observability at every layer, and extensibility for future enhancements.

**Design Philosophy:**
- **Configuration-First:** Agents defined via YAML/JSON configs, not code
- **Type-Safe:** Full type validation using Pydantic throughout
- **Observable:** Structured logging and metrics at every boundary
- **Resilient:** Retry logic, circuit breakers, graceful degradation
- **Testable:** Comprehensive mocking and test infrastructure
- **Extensible:** Plugin architecture for custom nodes and tools

---

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     User Applications                        │
│            (Web Apps, Microservices, CLI Tools)              │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │                             │
┌───────▼─────────┐        ┌──────────▼──────────┐
│   REST API      │        │  Python SDK         │
│  (FastAPI)      │        │  (Programmatic)     │
│                 │        │                     │
│ /agents         │        │ AgentLibrary        │
│ /tools          │        │ Agent               │
│ /execute        │        │ MCPGateway          │
│ /metrics        │        │ DockerManager       │
└────────┬────────┘        └──────────┬──────────┘
         │                            │
         └────────────┬───────────────┘
                      │
        ┌─────────────▼──────────────┐
        │                            │
        │   CORE LIBRARY LOGIC       │
        │   (6 Main Modules)         │
        │                            │
        └────┬────┬────┬────┬────┬───┘
             │    │    │    │    │
      ┌──────▼┐   │    │    │    │
      │ AGENT │   │    │    │    │
      │ CORE  │   │    │    │    │
      └──────┬┘   │    │    │    │
             │  ┌─▼─┐  │    │    │
             │  │MCP│  │    │    │
             │  │GTW│  │    │    │
             │  └─┬─┘  │    │    │
             │    │  ┌─▼─┐  │    │
             │    │  │DC │  │    │
             │    │  │KR │  │    │
             │    │  └─┬─┘  │    │
             │    │    │  ┌─▼──┐ │
             │    │    │  │CFG │ │
             │    │    │  └─┬──┘ │
             │    │    │    │ ┌──▼─┐ ┌──────┐
             │    │    │    │ │API │ │TEST  │
             │    │    │    │ └────┘ │/CLI  │
             │    │    │    │        └──────┘
        ┌────┴────┴────┴────┴────┴───────────┐
        │   Shared Infrastructure Layer       │
        │                                     │
        │  - Logging & Observability         │
        │  - Error Handling & Recovery       │
        │  - Caching & Performance           │
        │  - Persistence & Checkpointing     │
        │  - Authentication & Security       │
        └────────────┬────────────────────────┘
                     │
        ┌────────────┴────────────────────────┐
        │     External Integrations           │
        │                                     │
        │  ┌──────────────────────────────┐   │
        │  │  LangGraph (Graph Engine)    │   │
        │  └──────────────────────────────┘   │
        │  ┌──────────────────────────────┐   │
        │  │  Docker (Containers)         │   │
        │  └──────────────────────────────┘   │
        │  ┌──────────────────────────────┐   │
        │  │  MCP Servers (Tools)         │   │
        │  └──────────────────────────────┘   │
        │  ┌──────────────────────────────┐   │
        │  │  LLM APIs (OpenAI, etc)      │   │
        │  └──────────────────────────────┘   │
        └─────────────────────────────────────┘
```

---

## Module Breakdown & Organization

### **6 Core Modules**

Each module has its own `<module_name>_PLAN.md` file with detailed specifications:

#### **1. core/agent (core_agent_PLAN.md)**
- **Purpose:** LangGraph-based agent lifecycle and execution
- **Key Components:**
  - AgentConfig (validated configuration)
  - Agent (main orchestrator)
  - StateManager (state lifecycle)
  - NodeRegistry (node discovery)
  - GraphCompiler (validation & optimization)
  - ExecutionEngine (superstep execution)
- **Interfaces:** 6-8 public classes, 50+ methods
- **Dependencies:** langgraph, pydantic
- **Estimated LOC:** 2,500-3,500

#### **2. integration/mcp_gateway (integration_mcp_gateway_PLAN.md)**
- **Purpose:** MCP protocol abstraction and tool management
- **Key Components:**
  - MCPServerConfig (server definition)
  - ToolSchema (tool contract)
  - MCPGateway (tool registry & executor)
  - ServerConnector (connection management)
  - ProtocolHandler (message marshalling)
  - ToolDiscovery (schema caching)
- **Interfaces:** 4-5 public classes, 40+ methods
- **Dependencies:** httpx, pydantic
- **Estimated LOC:** 2,000-3,000

#### **3. integration/docker (integration_docker_PLAN.md)**
- **Purpose:** Docker container lifecycle management
- **Key Components:**
  - DockerContainerConfig (container definition)
  - DockerManager (container orchestration)
  - Container (container handle)
  - ContainerLifecycleEngine (startup/shutdown)
  - ImageManager (image pulling & caching)
  - NetworkConfigurator (networking setup)
- **Interfaces:** 5-6 public classes, 35+ methods
- **Dependencies:** docker, requests
- **Estimated LOC:** 1,800-2,500

#### **4. config (config_PLAN.md)**
- **Purpose:** Configuration management and validation
- **Key Components:**
  - ConfigLoader (main loader)
  - AgentLibConfig (root schema)
  - SchemaRegistry (schema management)
  - VariableInterpolator (templating)
  - ConfigValidator (validation engine)
- **Interfaces:** 4-5 public classes, 25+ methods
- **Dependencies:** pydantic, pyyaml
- **Estimated LOC:** 1,200-1,800

#### **5. api (api_PLAN.md)**
- **Purpose:** REST API and Python SDK interfaces
- **Key Components:**
  - AgentAPIServer (FastAPI app)
  - PythonSDK (programmatic interface)
  - Request/Response DTOs (validation)
  - Authentication & Authorization
  - Rate Limiting middleware
- **Interfaces:** 2-3 public classes, 30+ endpoints
- **Dependencies:** fastapi, uvicorn, pydantic
- **Estimated LOC:** 2,000-3,000

#### **6. testing/cli (testing_cli_PLAN.md)**
- **Purpose:** Testing utilities and CLI tools
- **Key Components:**
  - AgentTestHarness (test framework)
  - MockMCPServer (tool mocking)
  - MockDockerManager (container mocking)
  - CLI commands (click-based)
  - BenchmarkSuite (performance testing)
  - Example agents and nodes
- **Interfaces:** 6-8 public classes, 20+ CLI commands
- **Dependencies:** pytest, click, faker
- **Estimated LOC:** 3,000-4,000

---

## Data Flow: End-to-End Agent Execution

### **Scenario: User invokes an agent to process a query**

```
1. USER INITIATES
   User API call: POST /agents/support_agent/invoke
   ├─ Body: {"user_query": "What is my order status?"}
   └─ Header: Authorization: Bearer sk_...

2. API LAYER (api module)
   ├─ Authenticate API key
   ├─ Validate request body against schema
   ├─ Rate limit check
   └─ Route to AgentLibrary.invoke_agent()

3. CONFIGURATION LAYER (config module)
   ├─ Load agent configuration from cache/store
   ├─ Validate config against schema
   ├─ Resolve environment variables
   └─ Return validated AgentConfig

4. AGENT INITIALIZATION (core/agent module)
   ├─ Check if agent already compiled, use cache
   ├─ Create StateSchema from config
   ├─ Register all nodes from config
   ├─ Setup edges and conditional routing
   ├─ Compile LangGraph graph
   └─ Initialize checkpointer

5. EXECUTION BEGINS (core/agent module - ExecutionEngine)
   ├─ Create execution context (thread_id, start_time)
   ├─ Initialize state with user input
   └─ Begin supersteps:

   SUPERSTEP 1: Entry point node
   ├─ Node: "analyze_query"
   ├─ Input state: {"user_query": "..."}
   ├─ Execution: Classify intent, extract entities
   ├─ Output: {"intent": "order_status", "entities": {...}}
   ├─ Checkpoint saved
   └─ Emit log: {level: "INFO", node: "analyze_query", duration_ms: 45}

   SUPERSTEP 2: Conditional routing
   ├─ Router function evaluates intent
   ├─ Decision: Route to "lookup_order" node
   └─ State merged: {user_query, intent, entities, ...}

   SUPERSTEP 3: Tool invocation (MCP integration)
   ├─ Node: "lookup_order"
   ├─ Need to call "database.get_order" tool
   ├─ MCPGateway.invoke_tool()
   │  ├─ Find tool in registry
   │  ├─ Validate parameters against schema
   │  ├─ Lookup MCP server (Docker)
   │  ├─ Check health (HTTP GET /health)
   │  ├─ Invoke: tools/call with parameters
   │  ├─ Receive response: {order_id, status, eta}
   │  └─ Cache result (300s TTL)
   ├─ Return tool result to node
   ├─ Node processes result
   └─ State updated: {user_query, intent, order, ...}

   SUPERSTEP 4: Response generation
   ├─ Node: "generate_response"
   ├─ Call LLM (via LangChain): format response
   ├─ Output: {"response_text": "Your order is..."}
   ├─ Checkpoint saved
   └─ Mark as complete

6. EXECUTION ENDS (core/agent module)
   ├─ Collect all state updates
   ├─ Create final output state
   ├─ Calculate total execution time: 523ms
   └─ Return to API layer

7. API RESPONSE (api module)
   ├─ Format response
   ├─ Apply output schema filter
   ├─ Status: 200 OK
   ├─ Body: {
   │    "response": "Your order is on the way...",
   │    "execution_time_ms": 523,
   │    "tools_called": 1
   │  }
   ├─ Emit metrics:
   │  {execution_time_ms: 523, tools_called: 1, errors: 0}
   └─ Return to user

8. OBSERVABILITY (shared infrastructure)
   ├─ Structured logs written (JSON):
   │  {
   │    "timestamp": "2025-10-30T21:15:30Z",
   │    "level": "INFO",
   │    "module": "core.agent",
   │    "event": "agent_execution_completed",
   │    "agent_id": "support_agent",
   │    "execution_id": "exec_123",
   │    "duration_ms": 523,
   │    "steps": 4,
   │    "tools_called": 1,
   │    "cache_hits": 1,
   │    "error": null
   │  }
   ├─ Metrics sent to Prometheus:
   │  agent_execution_time_ms{agent="support_agent"} = 523
   │  agent_tools_called{agent="support_agent"} = 1
   └─ Trace recorded (if enabled)
```

---

## Key Design Patterns

### **1. Configuration-First Design**
- Agents defined via structured configs (YAML/JSON)
- No code changes needed to modify agent behavior
- Configs validated at load time
- Environment-specific overrides supported

### **2. Dependency Injection**
- All dependencies passed to constructors
- Easy to mock for testing
- Supports plugin architecture

### **3. Error Handling with Recovery**
- Exponential backoff for transient failures
- Circuit breaker for failing services
- Fallback mechanisms (retry other servers)
- User-friendly error messages

### **4. Structured Logging**
- JSON-formatted logs at all layer boundaries
- Context propagation (request ID, agent ID, thread ID)
- Metric collection on every operation
- Sensitive data masking

### **5. Caching Strategy**
- Tool schema cache (300s TTL)
- Compiled agent cache
- MCP server connection cache
- Node result cache (configurable)

### **6. Testing Pyramid**
- Unit tests: Individual modules with mocks
- Integration tests: Multiple modules together
- End-to-end tests: Full workflows with real services
- Example implementations for reference

---

## Configuration Hierarchy

```
User Config (config.yaml)
├─ Agent definitions
│  ├─ Node definitions
│  ├─ Edge definitions
│  └─ State schema
├─ MCP Gateway config
│  └─ Server definitions
├─ Docker config
│  └─ Container policies
└─ Observability config

Environment Variables (override user config)
├─ AGENT_LIB_LOG_LEVEL
├─ AGENT_LIB_AGENT_TIMEOUT_SECONDS
└─ ...

Defaults (built-in, lowest priority)
├─ Timeout: 300s
├─ Recursion limit: 25
├─ Cache TTL: 300s
└─ ...

Final Merged Config
├─ Validated at load time
├─ Type-coerced
├─ All references resolved
└─ Ready for use
```

---

## Error Handling Strategy

### **Layer 1: Input Validation**
- Request body schema validation
- Agent config validation
- Tool parameter validation
- Return: 400 Bad Request with detailed errors

### **Layer 2: Transient Errors**
- Network timeouts: Retry with exponential backoff
- Service unavailable: Try alternative server
- Resource exhausted: Queue and retry
- Max retries exceeded: Return 503 Service Unavailable

### **Layer 3: Permanent Errors**
- Agent not found: Return 404
- Invalid configuration: Return 400
- Insufficient permissions: Return 403
- Return: Specific HTTP status with error details

### **Layer 4: Unexpected Errors**
- Log full stack trace
- Assign error ID
- Return: 500 Internal Server Error with error ID
- User can reference error ID for support

---

## Performance Targets

| Operation | Target | Notes |
|-----------|--------|-------|
| Agent creation | <100ms | From config to compiled |
| Agent invocation | <500ms | Simple agent, single node |
| Tool discovery | <1000ms | First call; cached after |
| Tool invocation | <1000ms | Including network latency |
| Container startup | <30s | From image to health check pass |
| API response | <1s | Including full agent execution |
| Cache hit | <10ms | In-memory lookup |
| Config validation | <50ms | Full schema validation |

---

## Security Considerations

1. **API Authentication:** API keys with RBAC
2. **Secrets Management:** Never log credentials, mask in output
3. **Input Validation:** Strict validation at all boundaries
4. **Resource Limits:** CPU, memory, timeout per operation
5. **Audit Logging:** All config changes and sensitive operations
6. **Network:** TLS for remote MCP servers, validation of Docker socket

---

## Testing Strategy

### **Unit Tests** (70% of coverage)
- Mock all external dependencies
- Test individual module logic
- AgentTestHarness for agent testing
- 100% coverage of critical paths

### **Integration Tests** (20% of coverage)
- Multiple modules working together
- Mock external services (Docker, MCP)
- End-to-end workflows

### **E2E Tests** (10% of coverage)
- Real Docker containers
- Real MCP servers (if available)
- Performance benchmarks

### **Test Data**
- Fixture library with common configs
- Mock MCP servers with pre-defined tools
- Example agents ready to run

---

## Development Workflow

### **Phase 1: Requirements & Design** (This document)
- System requirements gathered
- Architecture designed
- Module plans created
- Data flows documented

### **Phase 2: Core Development**
- Start with `core/agent` module (foundation)
- Implement `config` module (dependency)
- Develop `integration/mcp_gateway`
- Develop `integration/docker`
- Add `api` layer
- Add `testing/cli` utilities

### **Phase 3: Integration**
- Wire modules together
- End-to-end testing
- Performance optimization
- Security review

### **Phase 4: Documentation & Release**
- API documentation (OpenAPI/Swagger)
- User guide with examples
- Troubleshooting guide
- Release to package manager (PyPI)

---

## File Structure

```
agent-lib/
├── src/
│   └── agent_lib/
│       ├── __init__.py
│       ├── core/
│       │   ├── agent/
│       │   │   ├── __init__.py
│       │   │   ├── agent.py (main Agent class)
│       │   │   ├── config.py (AgentConfig)
│       │   │   ├── state.py (StateManager)
│       │   │   ├── node_registry.py
│       │   │   ├── graph_compiler.py
│       │   │   ├── execution_engine.py
│       │   │   └── ...
│       │   └── ...
│       ├── integration/
│       │   ├── mcp_gateway/
│       │   │   ├── __init__.py
│       │   │   ├── gateway.py (MCPGateway)
│       │   │   ├── config.py (MCPServerConfig)
│       │   │   ├── server_connector.py
│       │   │   ├── protocol_handler.py
│       │   │   └── ...
│       │   ├── docker/
│       │   │   ├── __init__.py
│       │   │   ├── manager.py (DockerManager)
│       │   │   ├── config.py (DockerContainerConfig)
│       │   │   ├── lifecycle.py
│       │   │   └── ...
│       │   └── ...
│       ├── config/
│       │   ├── __init__.py
│       │   ├── loader.py (ConfigLoader)
│       │   ├── validator.py
│       │   ├── interpolator.py
│       │   └── ...
│       ├── api/
│       │   ├── __init__.py
│       │   ├── server.py (AgentAPIServer)
│       │   ├── sdk.py (PythonSDK)
│       │   ├── routes/
│       │   │   ├── agents.py
│       │   │   ├── tools.py
│       │   │   └── ...
│       │   └── ...
│       ├── testing/
│       │   ├── __init__.py
│       │   ├── harness.py (AgentTestHarness)
│       │   ├── mocks.py
│       │   └── ...
│       ├── cli/
│       │   ├── __init__.py
│       │   ├── main.py (Click CLI)
│       │   ├── commands/
│       │   │   ├── agent.py
│       │   │   ├── tool.py
│       │   │   └── ...
│       │   └── ...
│       └── shared/
│           ├── logging.py
│           ├── exceptions.py
│           ├── metrics.py
│           ├── caching.py
│           └── ...
├── tests/
│   ├── unit/
│   │   ├── core/
│   │   ├── integration/
│   │   ├── config/
│   │   ├── api/
│   │   └── ...
│   ├── integration/
│   │   └── ...
│   └── e2e/
│       └── ...
├── examples/
│   ├── agents/
│   │   ├── chatbot_agent.py
│   │   ├── router_agent.py
│   │   └── ...
│   ├── configs/
│   │   ├── simple_agent.yaml
│   │   ├── with_docker.yaml
│   │   └── ...
│   ├── mcp_servers/
│   │   ├── weather_server.py
│   │   └── ...
│   └── notebooks/
│       └── getting_started.ipynb
├── docs/
│   ├── architecture.md (this file)
│   ├── api_reference.md
│   ├── user_guide.md
│   ├── troubleshooting.md
│   └── examples/
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yaml
│   └── ...
├── pyproject.toml
├── setup.py
├── requirements.txt
├── tox.ini
├── .github/workflows/
│   ├── tests.yaml
│   ├── release.yaml
│   └── ...
└── README.md
```

---

## Deployment Considerations

### **Local Development**
- Run library directly: `python -m agent_lib.cli`
- Use mock Docker manager for testing
- Single-threaded execution

### **Docker Deployment**
- Containerize library with dependencies
- Mount config volume
- Expose REST API port
- Link to Docker socket (for container management)

### **Kubernetes Deployment**
- Deploy as Pod with sidecar (for Docker access)
- Use ConfigMap for configuration
- Persistent volume for checkpoints
- Service for REST API exposure

### **Scaling**
- Stateless API layer: horizontal scale
- Checkpointing backend: shared (PostgreSQL, Redis)
- MCP servers: scale independently
- Docker daemon: local or remote

---

## Monitoring & Observability

### **Metrics (Prometheus)**
```
agent_execution_time_ms{agent_name, status}
agent_tools_called{agent_name, tool_name}
agent_errors{agent_name, error_type}
mcp_tool_invocation_time_ms{tool_name, server_name}
docker_container_startup_time_ms{container_name}
api_request_latency_ms{endpoint, method}
cache_hit_rate{cache_type}
```

### **Logs (JSON)**
```
{
  "timestamp": "2025-10-30T21:15:30Z",
  "level": "INFO",
  "module": "core.agent",
  "event": "agent_execution_completed",
  "agent_id": "support_agent",
  "execution_id": "exec_123",
  "duration_ms": 523,
  "tags": ["production", "customer_support"]
}
```

### **Traces (OpenTelemetry)**
```
Trace spans:
- agent.invoke (root)
  - agent.compile
  - superstep.1 (analyze_query)
  - superstep.2 (lookup_order)
    - mcp_gateway.invoke_tool
    - tool.database.get_order
  - superstep.3 (generate_response)
    - llm.call
```

---

## What to Feed to Sonnet 4.5 Coding Agent

Use each `<module_name>_PLAN.md` file individually. For each module:

1. **Load the specific module plan** (e.g., `core_agent_PLAN.md`)
2. **Provide the module plan as system context** to the agent
3. **Request implementation** with:
   - "Implement the core_agent module according to this plan"
   - "Focus on system design, contracts, and error handling"
   - "Generate code that passes the structure outlined"

The agent will:
- Create the module structure matching the plan
- Implement all public interfaces specified
- Add comprehensive docstrings
- Handle all error cases
- Include test stubs

---

## Next Steps

1. **Review & Validate:** Review this architecture with team
2. **Create Module Plans:** ✓ Done (all plans created)
3. **Set Up Repository:** Create git repo with structure
4. **Implement Core Module:** Start with `core_agent`
5. **Iterative Development:** Follow module dependency order
6. **Integration:** Connect modules with clear contracts
7. **Testing:** Comprehensive test suite
8. **Documentation:** User guides and API docs
9. **Release:** Package and publish

---

## Appendix: Module Dependencies

```
Dependency Graph (topological order):

1. config (no dependencies within library)
2. core/agent (depends on config)
3. integration/mcp_gateway (depends on config)
4. integration/docker (depends on config)
5. api (depends on core/agent, mcp_gateway, docker)
6. testing/cli (depends on all others)

Shared Infrastructure (used by all):
- logging.py
- exceptions.py
- metrics.py
- caching.py
```

---

## Contact & Support

For questions about this architecture:
- Review the specific module plan (`<module_name>_PLAN.md`)
- Check the detailed data flow examples
- Refer to example implementations in `examples/`
- Review test implementations in `tests/`

---

**Document Version:** 1.0  
**Last Updated:** 2025-10-30  
**Status:** Complete - Ready for Implementation
