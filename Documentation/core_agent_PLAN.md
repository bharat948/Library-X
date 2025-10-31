# core_agent_PLAN.md

## Module Purpose
Implements all LangGraph-based agent logic and orchestration. Provides high-level APIs for creating, configuring, managing, and executing stateful AI agents with support for complex workflows, conditional routing, and multi-step processes.

---

## Core Responsibilities

1. **Agent Lifecycle Management**
   - Create agents from validated configuration (YAML/JSON)
   - Initialize graph state with proper type safety and validation
   - Load and register node functions dynamically
   - Handle agent compilation and initialization
   - Cleanup and teardown of agent resources

2. **State Management**
   - Define agent state schema (TypedDict or Pydantic models)
   - Implement state reducers for consistent state updates
   - Support nested state, private state channels
   - Handle state serialization/deserialization for persistence
   - Manage state snapshots for checkpointing

3. **Node Orchestration**
   - Define and register node functions (inference, tool calls, routing)
   - Support async and sync nodes
   - Handle node-level retry policies (with exponential backoff)
   - Node-level caching for expensive operations
   - Node lifecycle hooks (pre-execution, post-execution)

4. **Edge Management**
   - Define static edges (linear transitions)
   - Implement conditional edges with dynamic routing
   - Support for Conditional Entry Points (START node routing)
   - Send API support for map-reduce patterns
   - Command-based state updates with routing

5. **Execution & Control Flow**
   - Execute graphs with streaming support
   - Handle recursion limits (max super-steps)
   - Support for human-in-the-loop workflows with interrupts
   - Resume execution after interrupts
   - Visualization and debugging support

---

## Public API Interfaces

### **AgentConfig** (Data Model)
```
Purpose: Type-safe, validated configuration container
Required Fields:
  - agent_name: str
  - description: str
  - version: str (semver)
  - state_schema: Dict[str, type] or TypedDict reference
  - nodes: List[NodeDefinition]
  - edges: List[EdgeDefinition]
  - entry_point: str (node name)
  - exit_points: List[str] (END node references)
  - checkpointer_config: Optional[Dict]
  - recursion_limit: int = 25
  - timeout: Optional[int] (seconds)
  - retry_policy: Optional[RetryPolicyConfig]
  - cache_policy: Optional[CachePolicyConfig]

Validation:
  - All referenced node names must exist in nodes list
  - Entry point must exist in nodes
  - Exit points must be valid
  - State schema fields must have consistent types
  - Circular edges are allowed (for loop workflows)
  - No orphaned nodes (validation on compile)
```

### **NodeDefinition** (Data Model)
```
Purpose: Defines a single node in the agent graph
Required Fields:
  - name: str (unique within agent)
  - type: Literal["inference", "tool", "routing", "custom"]
  - handler: Callable or reference to handler function
  - description: str
  - input_schema: Dict (subset of state schema)
  - output_schema: Dict (state updates it produces)
  - retry_policy: Optional[RetryPolicyConfig]
  - cache_policy: Optional[CachePolicyConfig]
  - timeout: Optional[int]
  - metadata: Dict (tags, categories, etc.)

Constraints:
  - Handler must be deterministic for caching
  - Input/output schemas must align with state schema
  - Node names are case-sensitive and alphanumeric + underscores
```

### **EdgeDefinition** (Data Model)
```
Purpose: Defines transitions between nodes
Required Fields:
  - source: str (node name or START)
  - destination: str | List[str] (node names or END)
  - condition: Optional[Callable] (for conditional edges)
  - metadata: Dict

Constraints:
  - Both source and destination must exist
  - Conditional edges must return valid destination node names
  - Multiple destinations execute in parallel (same superstep)
```

### **Agent** (Main Class)
```
Purpose: Primary interface for agent management and execution

Methods:
  - __init__(config: AgentConfig)
    Initialize agent from configuration
  
  - compile() -> CompiledGraph
    Compile and validate graph structure
    Perform static analysis
    Return executable graph
  
  - invoke(input_state: Dict, config: Optional[RunnableConfig]) -> Dict
    Execute single pass through graph
    Return final state
  
  - stream(input_state: Dict, stream_mode: str = "values") -> Iterator[Dict]
    Stream execution results
    Modes: "values", "updates", "messages", "steps"
  
  - aget(input_state: Dict) -> Coroutine[Dict]
    Async execution of agent
  
  - astream(input_state: Dict) -> AsyncIterator[Dict]
    Async streaming
  
  - get_graph() -> RunnableGraph
    Return underlying LangGraph graph object
  
  - visualize() -> str (Mermaid diagram)
    Return ASCII/Mermaid visualization
  
  - get_state_schema() -> Dict
    Return full state schema
  
  - update_node(name: str, config: NodeDefinition)
    Runtime node update (compile again)
  
  - reset_state(thread_id: str)
    Clear persisted state for thread

Properties:
  - name: str
  - version: str
  - state_schema: Dict
  - nodes: List[str]
  - is_compiled: bool
  - checkpointer: Optional[Checkpointer]
```

---

## Internal Architecture

### **State Management Layer**
```
StateSchema:
  - Defines TypedDict or Pydantic model from config
  - Compiles reducers for each field
  - Supports nested objects and lists
  - Field-level type validation

StateUpdater:
  - Applies node output to current state
  - Uses reducers for consistent merging
  - Handles field overwrites vs. appends
  - Manages private state channels
```

### **Node Execution Layer**
```
NodeExecutor:
  - Wraps node functions with lifecycle hooks
  - Implements retry logic with exponential backoff
  - Manages node caching (in-memory or external)
  - Handles timeouts and cancellations
  - Records execution metrics

NodeRegistry:
  - In-memory registry of all nodes
  - Dynamic registration and deregistration
  - Lazy loading of node functions
  - Function signature validation
```

### **Graph Compiler**
```
GraphCompiler:
  - Validates complete graph structure
  - Detects cycles (for awareness, not blocking)
  - Analyzes data flow (which state fields flow where)
  - Optimizes parallel execution paths
  - Generates execution plan

GraphOptimizer:
  - Identifies parallelizable supersteps
  - Orders nodes for optimal cache hits
  - Suggests missing edges
  - Performance profiling hooks
```

### **Execution Engine**
```
ExecutionContext:
  - Manages thread_id for state persistence
  - Tracks execution steps and timestamps
  - Handles interrupts and resumption
  - Streaming support per step

SuperStepExecutor:
  - Executes all nodes in a superstep
  - Parallel node execution
  - Exception handling per node (with transactional rollback)
  - Checkpointing between steps
```

---

## Configuration & Validation

### **Configuration Loading**
```
load_agent_config(path: str) -> AgentConfig
  - Supports YAML, JSON, TOML
  - Variable interpolation (${ENV_VAR})
  - Schema validation against JSON Schema
  - Return validated AgentConfig
  
validate_config(config: Dict) -> Tuple[bool, List[str]]
  - Return validation status and error messages
```

### **Schema Validation**
```
validate_agent_schema(config: AgentConfig) -> ValidationResult
  - Check node names uniqueness
  - Check edges reference existing nodes
  - Check state schema completeness
  - Check for orphaned nodes
  - Return detailed error report
```

---

## Error Handling

### **Exceptions**
```
AgentError (base)
  - InvalidAgentConfig
  - NodeNotFound
  - InvalidStateSchema
  - EdgeValidationError
  - GraphCompilationError
  - ExecutionError (with node context)
  - TimeoutError
  - CheckpointError
```

### **Recovery Strategies**
```
1. Node Retry: Exponential backoff with jitter
2. State Rollback: On superstep exception
3. Checkpoint Recovery: Resume from last known good state
4. Graceful Degradation: Skip optional nodes, continue
```

---

## Extensibility Points

### **Hooks & Plugins**
```
- pre_compile_hook(config: AgentConfig) -> AgentConfig
- post_compile_hook(graph: CompiledGraph) -> None
- pre_execute_hook(state: Dict) -> Dict
- post_node_execution_hook(node_name: str, output: Dict) -> Dict
- on_error_hook(error: Exception, context: Dict) -> None
```

### **Custom Node Types**
```
Allow registration of custom node handlers:
  - register_node_type(type_name: str, handler: Callable)
  - Custom serialization/deserialization
  - Plugin-based node discovery
```

---

## Testing & Observability

### **Built-in Testing**
```
AgentTestHarness:
  - Mock node execution
  - Deterministic state injection
  - Capture execution traces
  - Assert state transitions
  - Performance benchmarking
```

### **Logging & Metrics**
```
Structured logging per:
  - Agent initialization
  - Node execution (input, output, duration, cache hit)
  - State transitions
  - Errors and retries
  - Checkpoint writes
  
Metrics:
  - execution_time_ms
  - node_execution_time_ms
  - cache_hit_rate
  - retry_count
  - superstep_count
  - memory_usage_mb
```

---

## Persistence & Checkpointing

### **Checkpoint Interface**
```
Checkpointer:
  - save_checkpoint(thread_id: str, step: int, state: Dict, metadata: Dict) -> str
  - load_checkpoint(thread_id: str, step: int) -> Dict
  - list_checkpoints(thread_id: str) -> List[CheckpointMetadata]
  - delete_checkpoint(thread_id: str, step: int) -> bool
  - clear_thread_history(thread_id: str) -> bool

Implementations:
  - InMemoryCheckpointer (for dev/testing)
  - SqliteCheckpointer (local persistence)
  - PostgresCheckpointer (production)
```

---

## Performance Considerations

1. **State Serialization**: Lazy serialization only on checkpoint write
2. **Reducer Efficiency**: Use operator.add for append-only lists
3. **Node Caching**: TTL-based with configurable retention
4. **Parallel Execution**: Automatic parallelization within supersteps
5. **Memory Management**: State pruning, old checkpoint cleanup

---

## Dependencies

- `langgraph` (>=0.2.50): Core graph execution
- `pydantic` (>=2.0): State schema validation
- `typing-extensions`: TypedDict and type annotations
- `python-json-logger`: Structured logging
- Optional: `redis` (for distributed caching)

---

## Success Criteria

✓ Agent creation from config in <100ms  
✓ Graph compilation with full validation  
✓ Single-threaded execution with streaming  
✓ State persistence across checkpoints  
✓ Structured logging at all touch points  
✓ 100% coverage for happy path  
✓ Clear error messages with remediation hints  
