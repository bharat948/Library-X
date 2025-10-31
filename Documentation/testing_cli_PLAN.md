# testing_cli_PLAN.md

## Module Purpose
Provides comprehensive testing utilities, CLI tools, and example implementations for developers working with the library. Includes test harnesses, mock implementations, integration test helpers, and command-line utilities for rapid development and debugging of agents and integrations.

---

## Core Responsibilities

1. **Testing Framework & Fixtures**
   - Agent test harness for mocking nodes
   - Mock MCP servers for tool testing
   - Mock Docker manager for container testing
   - State snapshot assertion helpers
   - Execution trace analysis tools

2. **CLI Commands**
   - Create and validate agent configurations
   - Invoke agents from command line
   - Discover and test tools
   - Manage containers and servers
   - Export metrics and logs
   - Debug and trace execution

3. **Example Implementations**
   - Example agents (chatbot, routing, multi-step)
   - Example custom nodes
   - Example MCP server implementations
   - Example Docker configurations
   - Example integration patterns

4. **Performance Testing**
   - Benchmark agent execution
   - Load testing tools
   - Memory profiling
   - Latency analysis

5. **Development Utilities**
   - Configuration validator CLI
   - Schema generator from configs
   - API documentation generator
   - Migration scripts

---

## Test Infrastructure

### **AgentTestHarness** (Main Class)
```
Purpose: Framework for unit testing agents

Usage:
  harness = AgentTestHarness(agent)
  harness.mock_node("analyze", return_value={"result": "ok"})
  result = harness.invoke({"input": "test"})
  harness.assert_state_updated("output", "test_result")

Methods:
  - __init__(agent: Agent)
    Initialize harness with agent
  
  - mock_node(node_name: str, return_value: Dict = None)
    Mock a specific node
    Optional: specify return value or side_effect
  
  - mock_tool(
      tool_name: str,
      server_name: str,
      return_value: Dict = None
    )
    Mock tool execution
  
  - set_node_side_effect(
      node_name: str,
      side_effect: Callable
    )
    Set custom behavior for node
  
  - invoke(input_state: Dict) -> Dict
    Execute agent with mocks active
    Return output state
  
  - invoke_node(node_name: str, state: Dict) -> Dict
    Execute single node in isolation
    Return node output
  
  - assert_node_called(node_name: str, times: int = 1)
    Assert node was called N times
  
  - assert_node_called_with(
      node_name: str,
      expected_input: Dict
    )
    Assert node called with specific input
  
  - assert_state_updated(key: str, expected_value: Any)
    Assert state field has expected value
  
  - assert_execution_time_less_than(seconds: float)
    Assert execution completed within time
  
  - get_execution_trace() -> ExecutionTrace
    Get detailed trace of execution
  
  - get_mock_calls() -> Dict[str, List[CallRecord]]
    Get all mock node calls
  
  - clear_mocks()
    Clear all mocks and reset state

Properties:
  - agent: Agent
  - mocks: Dict[str, Mock]
  - last_execution_trace: Optional[ExecutionTrace]
```

### **MockMCPServer** (for Tool Testing)
```
Purpose: Simulates MCP server for testing

Usage:
  mock_server = MockMCPServer()
  mock_server.register_tool("search", input_schema={...})
  mock_server.set_tool_response("search", {"results": [...]})
  
  gateway = MCPGateway()
  gateway.register_server(mock_server.get_config())

Methods:
  - register_tool(
      tool_name: str,
      input_schema: Dict,
      output_schema: Optional[Dict] = None,
      description: str = ""
    )
    Register tool in mock server
  
  - set_tool_response(
      tool_name: str,
      response: Dict
    )
    Set static response for tool
  
  - set_tool_handler(
      tool_name: str,
      handler: Callable
    )
    Set dynamic response handler
  
  - set_tool_error(
      tool_name: str,
      error: Dict
    )
    Configure tool to return error
  
  - get_call_history(tool_name: str) -> List[Dict]
    Get all calls to tool
  
  - assert_tool_called(tool_name: str, times: int = 1)
    Assert tool was called N times
  
  - assert_tool_called_with(
      tool_name: str,
      expected_params: Dict
    )
    Assert tool called with params
  
  - get_config() -> MCPServerConfig
    Get config for registering with gateway

Properties:
  - tools: Dict[str, ToolSchema]
  - call_history: Dict[str, List[CallRecord]]
  - server_address: str (address where mock listens)
```

### **MockDockerManager**
```
Purpose: Simulates Docker operations for testing

Usage:
  mock_docker = MockDockerManager()
  mock_docker.add_image("mcp-server:latest")
  container = mock_docker.create_and_start_container(config)

Methods:
  - add_image(image: str)
    Add image to mock registry
  
  - set_container_startup_delay(delay_seconds: float)
    Simulate startup time
  
  - set_container_to_fail_startup()
    Configure container to fail startup
  
  - get_container_logs(container_name: str) -> str
    Get logs for container
  
  - inject_port_conflict()
    Simulate port already in use error
  
  - record_all_calls()
    Enable call recording for assertions
  
  - assert_image_pulled(image: str)
    Assert image was pulled
  
  - assert_container_started(container_name: str)
    Assert container was started
  
  - assert_container_stopped(container_name: str)
    Assert container was stopped

Inherits all methods from DockerManager
```

### **ExecutionTrace** (Data Model)
```
Fields:
  - execution_id: str
  - agent_name: str
  - start_time: datetime
  - end_time: datetime
  - total_steps: int
  - steps: List[StepTrace]
    - step_number: int
    - node_name: str
    - state_before: Dict
    - state_after: Dict
    - duration_ms: float
    - error: Optional[str]
  - final_state: Dict
  - total_duration_ms: float

Methods:
  - print_summary()
    Print human-readable summary
  
  - export_json() -> str
    Export as JSON for logging
  
  - get_node_timings() -> Dict[str, float]
    Get execution time per node
  
  - get_state_changes() -> Dict[str, Any]
    Get all state modifications
```

---

## CLI Commands

### **agent-lib CLI**
```
Usage: agent-lib [COMMAND] [OPTIONS]

Agent Management:
  agent-lib create-agent <config.yaml>
    Create agent from config file
    
  agent-lib invoke <agent_name> <input.json>
    Invoke agent with input
    
  agent-lib list-agents
    List all registered agents
    
  agent-lib inspect-agent <agent_name>
    Show agent details and graph visualization
    
  agent-lib delete-agent <agent_name>
    Delete agent

Tool Management:
  agent-lib discover-tools [--server-name <name>]
    Discover all available tools
    
  agent-lib inspect-tool <tool_name> [--server-name <name>]
    Show tool schema and examples
    
  agent-lib test-tool <tool_name> <params.json> [--server-name <name>]
    Execute tool and display results

Server Management:
  agent-lib list-servers
    List MCP servers
    
  agent-lib server-status <server_name>
    Show server status details
    
  agent-lib restart-server <server_name>
    Restart server container

Configuration:
  agent-lib validate-config <config.yaml>
    Validate config against schema
    
  agent-lib generate-schema <--agent | --mcp | --docker>
    Generate JSON schema for config type

Debugging:
  agent-lib trace-agent <agent_name> <input.json>
    Execute with detailed trace output
    
  agent-lib export-logs <agent_name> [--format json|text]
    Export agent execution logs
    
  agent-lib export-metrics [--agent-name <name>]
    Export metrics (Prometheus format)

System:
  agent-lib health-check
    Check system health
    
  agent-lib version
    Show library version
```

---

## Example Agents

### **1. Simple Chatbot Agent**
```
Location: examples/agents/chatbot_agent.py

Features:
- Multi-turn conversation
- State persistence
- Response generation node
- Error recovery

Example invocation:
  agent.invoke({"user_message": "Hello!"})
```

### **2. Multi-Step Router Agent**
```
Location: examples/agents/router_agent.py

Features:
- Input routing based on intent
- Multiple parallel processing paths
- Result aggregation
- Conditional branching

Example invocation:
  agent.invoke({
    "query": "Calculate 5 + 3",
    "intent": "arithmetic"
  })
```

### **3. Tool-Using Agent**
```
Location: examples/agents/tool_agent.py

Features:
- Dynamic tool discovery
- Tool selection and invocation
- Result interpretation
- Error handling for failed tools

Example invocation:
  agent.invoke({"user_request": "Search for Python tutorials"})
```

---

## Example Custom Nodes

### **LLM Call Node**
```
Location: examples/nodes/llm_node.py

Purpose: Call LLM with state
Handles: Message formatting, response parsing
Integrates: OpenAI, Anthropic

Usage in agent:
  builder.add_node("call_llm", llm_node)
```

### **Tool Call Node**
```
Location: examples/nodes/tool_node.py

Purpose: Call MCP tools
Handles: Parameter validation, error recovery
Integrates: MCPGateway

Usage in agent:
  builder.add_node("call_tool", tool_node)
```

### **Conditional Routing Node**
```
Location: examples/nodes/routing_node.py

Purpose: Route based on state
Handles: Intent classification, confidence scoring
Integrates: Custom classification logic

Usage in agent:
  builder.add_conditional_edges("analyze", route_decision)
```

---

## Example MCP Server

### **Weather MCP Server**
```
Location: examples/mcp_servers/weather_server.py

Tools:
  - get_weather(city: str) -> weather_data
  - get_forecast(city: str, days: int) -> forecast

Features:
- Mock weather data
- Error handling
- Request logging

Docker:
  docker run -p 3000:3000 mcp-weather-server:latest
```

---

## Performance Testing

### **BenchmarkSuite** (Main Class)
```
Purpose: Performance benchmarking for agents

Usage:
  bench = BenchmarkSuite(agent)
  bench.benchmark_invoke(iterations=1000)
  bench.print_report()

Methods:
  - benchmark_invoke(iterations: int = 100)
    Benchmark agent invocation
  
  - benchmark_node(node_name: str, iterations: int = 100)
    Benchmark single node
  
  - memory_profile(iterations: int = 10)
    Profile memory usage
  
  - latency_percentiles() -> Dict
    Get p50, p95, p99 latencies
  
  - throughput() -> float
    Get requests/second
  
  - print_report()
    Print detailed benchmark report

Properties:
  - results: Dict[str, BenchmarkResult]
```

---

## Integration Tests

### **IntegrationTestSuite**
```
Purpose: End-to-end integration tests

Tests:
  - Full agent workflow with real MCP servers
  - Docker container lifecycle
  - State persistence across restarts
  - Multi-agent scenarios

Usage:
  pytest tests/integration/ -v
```

---

## Dependencies

- `pytest` (>=7.0): Testing framework
- `pytest-asyncio`: Async test support
- `pytest-cov`: Coverage reporting
- `faker`: Generate fake data for tests
- `memory-profiler`: Memory profiling
- `click` (>=8.0): CLI framework
- `tabulate`: CLI table formatting
- `colorama`: Colored output

---

## Success Criteria

✓ Comprehensive test harness with mocking  
✓ Full CLI command suite  
✓ Working example agents and nodes  
✓ Example MCP server implementations  
✓ Performance benchmarking tools  
✓ Integration test suite  
✓ Documentation for all tools  
✓ 100% test coverage for core modules  
