# CODING_STANDARDS_AND_GUIDELINES.md

# Comprehensive Coding Standards & Guidelines for Sonnet 4.5 Agent

## Purpose

This document establishes professional coding standards that ensure consistency, maintainability, and quality across all modules of the Agent Library. These guidelines reflect industry best practices and professional development practices.

---

## 1. Code Organization & Structure

### **1.1 File Organization**

```
module_name/
├── __init__.py              # Public API exports
├── main.py                  # Main classes
├── models.py                # Pydantic models & data structures
├── config.py                # Configuration handling
├── exceptions.py            # Custom exceptions
├── validators.py            # Validation logic
├── utils.py                 # Helper functions
├── logger.py                # Logging setup
└── constants.py             # Module constants
```

**Rules:**
- One responsibility per file
- Max 500 lines per file (enforced via linter)
- Group related functionality
- No circular imports

### **1.2 Import Organization**

**Order (strictly):**
```python
# 1. Standard library
import asyncio
import logging
from typing import Dict, List, Optional
from pathlib import Path

# 2. Third-party libraries (alphabetical)
import pydantic
from fastapi import FastAPI
from langgraph import Graph

# 3. Local imports (relative)
from ..config import ConfigLoader
from ..exceptions import AgentError
from .models import AgentConfig
from .utils import validate_input
```

**Rules:**
- Separate each group with blank line
- Alphabetical within groups
- Use absolute imports in public API
- Use relative imports within module
- Never import * (explicit is better)

### **1.3 Module Exports**

```python
# __init__.py
from .main import Agent, AgentConfig
from .exceptions import AgentError, InvalidStateError

__all__ = [
    "Agent",
    "AgentConfig",
    "AgentError",
    "InvalidStateError",
]

__version__ = "1.0.0"
```

**Rules:**
- Always define `__all__`
- Include version info
- Export only public API
- Document exported items

---

## 2. Naming Conventions

### **2.1 Naming Rules**

| Element | Convention | Example |
|---------|-----------|---------|
| Classes | PascalCase | `AgentConfig`, `NodeRegistry` |
| Functions | snake_case | `create_agent()`, `validate_input()` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRIES`, `DEFAULT_TIMEOUT_MS` |
| Private | `_snake_case` | `_validate_state()`, `_internal_cache` |
| Protected | `_snake_case` (prefix) | `_protected_method` |
| Type Variables | PascalCase | `T`, `ConfigType`, `StateType` |
| Enum members | UPPER_SNAKE_CASE | `STATUS_RUNNING`, `ERROR_TYPE_TIMEOUT` |

**Rules:**
- Use intention-revealing names
- Avoid single letters except loop counters
- Avoid ambiguous abbreviations
- Use full words, not acronyms (except well-known: HTTP, JSON)

### **2.2 Naming Anti-Patterns (AVOID)**

```python
# ✗ BAD: Ambiguous
def process(x):
    return x.do_stuff()

# ✓ GOOD: Clear intent
def process_agent_request(request_data: RequestData) -> Dict:
    return request_data.execute_workflow()

# ✗ BAD: Single letters
def a(b, c):
    return b + c

# ✓ GOOD: Descriptive names
def calculate_total_cost(base_price: float, tax_rate: float) -> float:
    return base_price + tax_rate

# ✗ BAD: Cryptic abbreviations
def calc_tm_mng(cfg):
    return cfg.to

# ✓ GOOD: Full words
def calculate_timeout_manager(config: Config):
    return config.timeout_manager
```

---

## 3. Type Hints & Annotations

### **3.1 Type Hint Requirements**

**All public functions must have:**
```python
def create_agent(
    name: str,
    config: AgentConfig,
    optional_param: Optional[int] = None,
) -> Agent:
    """
    Create a new agent from configuration.
    
    Args:
        name: Agent identifier (must be unique)
        config: Validated agent configuration
        optional_param: Optional parameter (defaults to None)
    
    Returns:
        Initialized Agent instance
    
    Raises:
        InvalidAgentConfig: If config validation fails
        AgentAlreadyExists: If agent with name already exists
    """
    # implementation
    pass
```

**Rules:**
- Type hint all parameters
- Type hint all return values
- Use `Optional[T]` not `T | None` (Python 3.9 compat)
- Use `Union[A, B]` for multiple types
- Use `Literal["value1", "value2"]` for enums
- Use `Callable[[ArgTypes], ReturnType]` for functions
- Never use `Any` except when truly dynamic

### **3.2 Type Hint Best Practices**

```python
# ✓ GOOD: Specific types
def process_state(state: Dict[str, Any]) -> StateUpdate:
    pass

# ✓ GOOD: Use TypedDict for structure
from typing import TypedDict

class AgentState(TypedDict):
    user_input: str
    agent_response: str
    metadata: Dict[str, Any]

def invoke(state: AgentState) -> AgentState:
    pass

# ✓ GOOD: Use generics for containers
def batch_process(items: List[Item]) -> Dict[str, Result]:
    pass

# ✓ GOOD: Use Protocol for interfaces
from typing import Protocol

class Executor(Protocol):
    def execute(self, input_data: Dict) -> Dict:
        ...

# ✗ AVOID: Loose typing
def process(data):  # Missing type hints
    return data

# ✗ AVOID: Using Any excessively
def handle(param: Any) -> Any:  # Too vague
    pass
```

### **3.3 Pydantic Models**

```python
from pydantic import BaseModel, Field, validator
from typing import Optional, List

class NodeDefinition(BaseModel):
    """Defines a single node in agent graph."""
    
    name: str = Field(..., min_length=1, max_length=100)
    node_type: str = Field(..., description="Type of node")
    handler: str = Field(..., description="Callable reference")
    timeout_seconds: Optional[int] = Field(
        default=None,
        ge=1,  # greater than or equal
        le=3600,
        description="Timeout in seconds"
    )
    retry_count: int = Field(default=3, ge=0, le=10)
    
    @validator("name")
    def validate_name(cls, v):
        if not v.replace("_", "").isalnum():
            raise ValueError("Name must be alphanumeric with underscores")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "analyze_query",
                "node_type": "inference",
                "handler": "llm.call",
                "timeout_seconds": 30
            }
        }
```

**Rules:**
- Inherit from BaseModel
- Use Field() for defaults and validation
- Define validators for complex rules
- Provide helpful error messages
- Include Config class with examples
- Use type hints everywhere

---

## 4. Documentation Standards

### **4.1 Module Docstrings**

```python
"""
Core agent orchestration and execution module.

This module provides the main Agent class and related utilities for creating,
configuring, and executing LangGraph-based agents with state management,
node orchestration, and execution control.

Key Components:
    - Agent: Main orchestrator for agent lifecycle
    - StateManager: Handles agent state transitions
    - NodeRegistry: Manages available nodes

Example:
    >>> from agent_lib import Agent, AgentConfig
    >>> config = AgentConfig.from_file("config.yaml")
    >>> agent = Agent(config)
    >>> result = agent.invoke({"query": "Hello"})

Note:
    This module requires LangGraph >= 0.2.50 and Pydantic >= 2.0
"""
```

### **4.2 Class Docstrings**

```python
class Agent:
    """
    Main orchestrator for creating and executing LangGraph agents.
    
    The Agent class manages the complete lifecycle of an agent including
    configuration loading, state management, node registration, and
    execution. It supports both synchronous and asynchronous execution
    with streaming capabilities.
    
    Attributes:
        name: Agent identifier (read-only)
        config: Validated agent configuration (read-only)
        is_compiled: Whether agent graph has been compiled (read-only)
    
    Example:
        >>> agent = Agent(config)
        >>> result = agent.invoke({"input": "data"})
        >>> async for step in agent.astream(input_data):
        ...     print(f"Step: {step}")
    
    Note:
        Agents must be compiled before execution. Use compile() or
        invoke() which auto-compiles.
    
    Warning:
        Do not share Agent instances across threads without synchronization.
    """
    
    def __init__(self, config: AgentConfig) -> None:
        """
        Initialize agent from configuration.
        
        Args:
            config: Validated agent configuration
        
        Raises:
            InvalidAgentConfig: If config is invalid
            GraphCompilationError: If graph compilation fails
        
        Example:
            >>> config = AgentConfig.from_file("agent.yaml")
            >>> agent = Agent(config)
        """
        pass
```

### **4.3 Function/Method Docstrings**

```python
def invoke(
    self,
    input_state: Dict[str, Any],
    config: Optional[RunnableConfig] = None,
    timeout_seconds: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Execute agent with given input state (blocking call).
    
    Executes the agent graph synchronously, returning the final output
    state after all nodes have been processed. Supports custom runtime
    configuration and timeouts.
    
    Args:
        input_state: Initial state for agent execution. Must contain
            all required state fields as defined in state schema.
        config: Optional runtime configuration (thread ID, debug, etc.)
        timeout_seconds: Optional timeout in seconds. If exceeded,
            raises TimeoutError. If None, uses agent default.
    
    Returns:
        Final state dict after all execution steps complete.
    
    Raises:
        TimeoutError: If execution exceeds timeout_seconds
        ExecutionError: If any node raises an exception
        InvalidStateError: If input state fails validation
    
    Example:
        >>> result = agent.invoke(
        ...     {"user_query": "What is 2+2?"},
        ...     timeout_seconds=30
        ... )
        >>> print(result["response"])
    
    See Also:
        stream(): For streaming results step-by-step
        aget(): For async execution
    """
    pass
```

### **4.4 Docstring Format**

**Use Google-style docstrings:**
```
Summary line (one sentence).

Longer description (multi-paragraph if needed). Explain the purpose,
behavior, and any important implementation details.

Args:
    param1: Description of param1 (include type info if not in signature)
    param2: Description of param2

Returns:
    Description of return value (include type info if not in signature)

Raises:
    ExceptionType: When this exception is raised and why

Example:
    >>> code_example()
    expected_output

Note:
    Additional context or warnings
"""
```

**Rules:**
- First line is summary (max 79 chars)
- Blank line between summary and body
- Include all parameters and return values
- List all possible exceptions
- Provide working examples
- Use backticks for code references

---

## 5. Error Handling & Exceptions

### **5.1 Exception Hierarchy**

```python
# base exceptions module
class AgentLibError(Exception):
    """Base exception for all agent library errors."""
    
    def __init__(
        self,
        message: str,
        error_code: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.cause = cause
        super().__init__(self.message)
    
    def __str__(self) -> str:
        return f"{self.error_code}: {self.message}"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details,
        }


class ConfigError(AgentLibError):
    """Raised when configuration is invalid."""
    pass


class InvalidAgentConfig(ConfigError):
    """Raised when agent config fails validation."""
    pass


class NodeNotFoundError(AgentLibError):
    """Raised when referenced node doesn't exist."""
    pass


class ExecutionError(AgentLibError):
    """Raised during agent execution."""
    pass


class NodeExecutionError(ExecutionError):
    """Raised when a node fails during execution."""
    
    def __init__(
        self,
        message: str,
        node_name: str,
        node_input: Dict,
        **kwargs
    ):
        super().__init__(message, "NODE_EXECUTION_ERROR", **kwargs)
        self.details["node_name"] = node_name
        self.details["node_input"] = node_input
```

### **5.2 Exception Usage Patterns**

```python
# ✓ GOOD: Specific exception with context
def get_node(name: str) -> NodeDefinition:
    if name not in self.nodes:
        raise NodeNotFoundError(
            message=f"Node '{name}' not found in agent",
            error_code="NODE_NOT_FOUND",
            details={
                "requested_node": name,
                "available_nodes": list(self.nodes.keys()),
            }
        )
    return self.nodes[name]


# ✓ GOOD: Chain exceptions with cause
def invoke_tool(tool_name: str, params: Dict) -> Dict:
    try:
        return self.gateway.invoke(tool_name, params)
    except MCPTimeoutError as e:
        raise ExecutionError(
            message=f"Tool '{tool_name}' execution timed out after {e.timeout}s",
            error_code="TOOL_TIMEOUT",
            details={"tool": tool_name, "timeout": e.timeout},
            cause=e
        )


# ✓ GOOD: Context manager for cleanup on error
def execute_with_cleanup(self):
    resource = self._acquire_resource()
    try:
        self._do_work(resource)
    except Exception as e:
        logger.error("Work failed, cleaning up", exc_info=True)
        raise
    finally:
        self._release_resource(resource)


# ✗ AVOID: Generic exceptions
raise Exception("Something went wrong")

# ✗ AVOID: Silent failures
try:
    something()
except:
    pass  # Never do this!

# ✗ AVOID: Exception swallowing
try:
    something()
except SomeError:
    pass  # At least log it!
```

### **5.3 Logging with Exceptions**

```python
import logging

logger = logging.getLogger(__name__)

# ✓ GOOD: Log with full context
try:
    agent.invoke(input_state)
except ExecutionError as e:
    logger.error(
        "Agent execution failed",
        extra={
            "agent_id": self.agent_id,
            "error_code": e.error_code,
            "error_details": e.details,
        },
        exc_info=True,  # Includes full traceback
    )
    raise

# ✓ GOOD: Structured logging
logger.info(
    "Agent execution started",
    extra={
        "agent_id": agent_id,
        "event": "execution_started",
        "timestamp": datetime.utcnow().isoformat(),
    }
)
```

---

## 6. Logging Standards

### **6.1 Logging Setup**

```python
# logger.py
import logging
import json
from pythonjsonlogger import jsonlogger

def setup_logging(level: str = "INFO") -> None:
    """Setup structured JSON logging."""
    
    logger = logging.getLogger()
    logger.setLevel(level)
    
    # JSON formatter for file
    handler = logging.StreamHandler()
    formatter = jsonlogger.JsonFormatter(
        "%(timestamp)s %(level)s %(name)s %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)


# In your modules
logger = logging.getLogger(__name__)
```

### **6.2 Logging Patterns**

```python
# ✓ GOOD: Structured logging with context
logger.info(
    "Agent execution completed",
    extra={
        "agent_id": agent_id,
        "execution_time_ms": elapsed_ms,
        "steps": step_count,
        "status": "success",
        "timestamp": datetime.utcnow().isoformat(),
    }
)

# ✓ GOOD: Logging with context for debugging
logger.debug(
    "State update received",
    extra={
        "node_name": node_name,
        "state_keys": list(state.keys()),
        "state_hash": hash(state),  # For correlation
    }
)

# ✓ GOOD: Error logging with exception info
try:
    something()
except Exception as e:
    logger.error(
        "Operation failed",
        extra={"error": str(e)},
        exc_info=True
    )

# ✗ AVOID: Logging with string formatting
logger.info(f"Agent {agent_id} started")  # Bad

# ✓ GOOD: Use extra dict instead
logger.info("Agent started", extra={"agent_id": agent_id})

# ✗ AVOID: Logging secrets
logger.info(f"API key: {api_key}")  # NEVER

# ✓ GOOD: Mask sensitive data
logger.info(
    "API authentication",
    extra={"api_key_prefix": api_key[:8]}
)
```

---

## 7. Testing Standards

### **7.1 Test File Organization**

```
tests/
├── conftest.py                    # Shared fixtures
├── unit/
│   ├── core/
│   │   ├── test_agent.py
│   │   ├── test_state_manager.py
│   │   └── test_node_registry.py
│   ├── integration/
│   │   ├── test_mcp_gateway.py
│   │   └── test_docker_manager.py
│   └── conftest.py               # Unit test fixtures
├── integration/
│   ├── test_agent_with_tools.py
│   ├── test_full_workflow.py
│   └── conftest.py               # Integration fixtures
└── e2e/
    └── test_real_docker_containers.py
```

### **7.2 Test Naming & Structure**

```python
# ✓ GOOD: Clear test names describing behavior
def test_agent_invocation_returns_final_state() -> None:
    """Test that agent.invoke() returns final state."""
    pass

def test_agent_raises_timeout_error_when_exceeds_limit() -> None:
    """Test that TimeoutError raised when execution exceeds timeout."""
    pass

def test_node_caching_improves_performance() -> None:
    """Test that node result caching reduces execution time."""
    pass


# ✓ GOOD: Test structure (Arrange-Act-Assert)
def test_create_agent_with_valid_config() -> None:
    # Arrange
    config = AgentConfig.from_dict(VALID_CONFIG)
    
    # Act
    agent = Agent(config)
    
    # Assert
    assert agent.name == "test_agent"
    assert agent.is_compiled is False


# ✗ AVOID: Vague test names
def test_agent():  # What does this test?
    pass

def test_something():  # No intent
    pass
```

### **7.3 Test Fixtures**

```python
# conftest.py
import pytest
from unittest.mock import Mock, MagicMock

@pytest.fixture
def valid_agent_config() -> Dict:
    """Fixture: Valid agent configuration."""
    return {
        "agent_name": "test_agent",
        "description": "Test agent",
        "state_schema": {...},
        "nodes": [...],
        "edges": [...],
    }

@pytest.fixture
def agent(valid_agent_config: Dict) -> Agent:
    """Fixture: Initialized agent."""
    config = AgentConfig.from_dict(valid_agent_config)
    return Agent(config)

@pytest.fixture
def mock_mcp_gateway() -> Mock:
    """Fixture: Mocked MCP gateway."""
    mock = MagicMock()
    mock.invoke_tool.return_value = {"result": "success"}
    return mock

@pytest.fixture
def mock_docker_manager() -> Mock:
    """Fixture: Mocked Docker manager."""
    mock = MagicMock()
    mock.create_and_start_container.return_value = Mock(
        name="test_container",
        is_healthy=True
    )
    return mock
```

### **7.4 Test Assertions**

```python
# ✓ GOOD: Specific assertions
assert result["status"] == "success"
assert len(executed_nodes) == 5
assert execution_time_ms < 1000

# ✓ GOOD: Assertion messages
assert result["status"] == "success", (
    f"Expected status=success, got {result['status']}"
)

# ✗ AVOID: Generic assertTrue
assert result  # What are we asserting?

# ✗ AVOID: Multiple assertions (hard to debug)
assert a == 1 and b == 2 and c == 3  # Bad

# ✓ GOOD: Separate assertions
assert a == 1
assert b == 2
assert c == 3
```

---

## 8. Performance & Optimization

### **8.1 Performance Profiling**

```python
import time
from functools import wraps

def profile_execution(func):
    """Decorator to profile function execution time."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        duration_ms = (time.perf_counter() - start) * 1000
        
        logger.info(
            f"Execution profile for {func.__name__}",
            extra={"duration_ms": duration_ms}
        )
        return result
    return wrapper

# Usage
@profile_execution
def invoke_agent(state: Dict) -> Dict:
    pass
```

### **8.2 Caching Patterns**

```python
from functools import lru_cache
from typing import Tuple

# ✓ GOOD: LRU cache for expensive operations
@lru_cache(maxsize=128)
def compile_agent(config_hash: str) -> CompiledGraph:
    """Cache compiled graphs by config hash."""
    pass

# ✓ GOOD: TTL-based cache
class CacheWithTTL:
    def __init__(self, ttl_seconds: int = 300):
        self._cache = {}
        self._timestamps = {}
        self._ttl = ttl_seconds
    
    def get(self, key: str) -> Optional[Any]:
        if key not in self._cache:
            return None
        
        if time.time() - self._timestamps[key] > self._ttl:
            del self._cache[key]
            del self._timestamps[key]
            return None
        
        return self._cache[key]
    
    def set(self, key: str, value: Any) -> None:
        self._cache[key] = value
        self._timestamps[key] = time.time()
```

### **8.3 Async Best Practices**

```python
import asyncio

# ✓ GOOD: Async functions for I/O-bound operations
async def invoke_tool_async(
    tool_name: str,
    params: Dict
) -> Dict:
    """Non-blocking tool invocation."""
    result = await self.gateway.ainvoke(tool_name, params)
    return result

# ✓ GOOD: Gather for parallel operations
async def execute_parallel_nodes(
    nodes: List[str],
    state: Dict
) -> List[Dict]:
    """Execute multiple nodes in parallel."""
    tasks = [self._execute_node(node, state) for node in nodes]
    return await asyncio.gather(*tasks)

# ✗ AVOID: Blocking operations in async code
async def bad_async_function():
    time.sleep(1)  # Blocks event loop!
    return result

# ✓ GOOD: Use asyncio.sleep instead
async def good_async_function():
    await asyncio.sleep(1)  # Non-blocking
    return result
```

---

## 9. Security Best Practices

### **9.1 Input Validation**

```python
# ✓ GOOD: Validate all inputs
def invoke(self, input_state: Dict[str, Any]) -> Dict[str, Any]:
    # Validate against schema
    try:
        validated_state = self.state_schema.validate(input_state)
    except ValidationError as e:
        raise InvalidStateError(
            message="Input state validation failed",
            error_code="INVALID_INPUT",
            details={"errors": e.errors()},
        )
    return self._execute(validated_state)

# ✓ GOOD: Constrain input sizes
def process_query(self, query: str) -> str:
    MAX_QUERY_SIZE = 10000
    if len(query) > MAX_QUERY_SIZE:
        raise ValueError(f"Query exceeds max size of {MAX_QUERY_SIZE}")
    return self._process(query)
```

### **9.2 Secrets Handling**

```python
# ✗ NEVER: Store secrets in code
API_KEY = "sk_live_123456789"

# ✓ GOOD: Load from environment
import os
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable not set")

# ✓ GOOD: Mask in logs
def log_connection(api_key: str) -> None:
    masked = f"{api_key[:8]}...{api_key[-4:]}" if api_key else "MISSING"
    logger.info(f"Connecting with API key: {masked}")

# ✓ GOOD: Use Pydantic SecretStr
from pydantic import SecretStr

class Config(BaseModel):
    api_key: SecretStr
    
    # SecretStr is not logged by default
```

### **9.3 Resource Limits**

```python
# ✓ GOOD: Enforce timeouts
def invoke_with_timeout(self, state: Dict, timeout_ms: int) -> Dict:
    try:
        return asyncio.run(
            asyncio.wait_for(
                self._ainvoke(state),
                timeout=timeout_ms / 1000
            )
        )
    except asyncio.TimeoutError:
        raise TimeoutError(f"Execution exceeded {timeout_ms}ms")

# ✓ GOOD: Limit resource usage
def check_resource_limits(self) -> None:
    import psutil
    process = psutil.Process()
    
    memory_mb = process.memory_info().rss / 1024 / 1024
    if memory_mb > self.max_memory_mb:
        raise ResourceError(f"Memory usage {memory_mb}MB exceeds limit")
```

---

## 10. Code Review Checklist

### **Before Submitting Code Review**

**Functionality:**
- [ ] Code implements spec from module plan
- [ ] All happy paths tested
- [ ] All error paths tested
- [ ] Edge cases handled
- [ ] Performance targets met

**Quality:**
- [ ] No type errors (pass mypy)
- [ ] No linting issues (pass ruff)
- [ ] Follows naming conventions
- [ ] Functions under 30 lines (avg)
- [ ] Cyclomatic complexity < 10

**Documentation:**
- [ ] All public APIs documented
- [ ] Complex logic explained
- [ ] Configuration options documented
- [ ] Examples provided
- [ ] Docstrings use Google style

**Testing:**
- [ ] Unit tests cover happy path
- [ ] Unit tests cover error paths
- [ ] Integration tests pass
- [ ] Test coverage > 80%
- [ ] No flaky tests

**Error Handling:**
- [ ] All external calls wrapped in try-catch
- [ ] Specific exceptions raised
- [ ] Error messages are helpful
- [ ] Errors logged with context
- [ ] Recovery strategies in place

**Logging:**
- [ ] All major operations logged
- [ ] Sensitive data masked
- [ ] Structured logging format
- [ ] Appropriate log levels
- [ ] No excessive logging

**Security:**
- [ ] All inputs validated
- [ ] No secrets in code
- [ ] Resource limits enforced
- [ ] No hardcoded values
- [ ] API keys/tokens from env

**Performance:**
- [ ] No O(n²) algorithms without reason
- [ ] Expensive operations cached
- [ ] Async for I/O-bound operations
- [ ] Memory leaks checked
- [ ] Database queries optimized

---

## 11. Git Commit Standards

### **11.1 Commit Message Format**

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type:** `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `chore`  
**Scope:** Module name (e.g., `agent`, `mcp_gateway`, `docker`)  
**Subject:** Imperative, present tense, lowercase (50 chars max)

**Example:**
```
feat(agent): add support for node result caching

Implement LRU cache for node results with configurable TTL.
Cache is invalidated when node configuration changes.

Performance improvement: 15% reduction in execution time
for agents with repeated node calls.

Closes #123
```

### **11.2 Commit Rules**

- One logical change per commit
- Include tests with features
- Keep commits atomic and reversible
- Write descriptive commit messages
- Link to issue trackers when relevant

---

## 12. Dependency Management

### **12.1 Dependency Rules**

```
# ✓ GOOD: Pin major version
pydantic>=2.0,<3.0
langgraph>=0.2.50,<1.0

# ✓ GOOD: Specify range for stability
fastapi>=0.100,<0.110

# ✗ AVOID: Unpinned dependencies
pydantic  # Could break at any version

# ✗ AVOID: Too loose
fastapi>=0.1  # Too broad range
```

### **12.2 Dependency Organization**

```
# requirements.txt
# Core dependencies
pydantic>=2.0,<3.0
langgraph>=0.2.50,<1.0

# API
fastapi>=0.100,<0.110
uvicorn>=0.24,<0.25

# Development
pytest>=7.0,<8.0
pytest-asyncio>=0.21,<0.22
```

---

## 13. Consistent Development Patterns

### **13.1 Configuration Pattern**

**Always follow:**
```python
# 1. Load from file/env
config_data = load_config_from_file("config.yaml")

# 2. Validate with Pydantic
config = AgentConfig.model_validate(config_data)

# 3. Use validated config
agent = Agent(config)
```

### **13.2 Resource Acquisition Pattern**

**Always follow:**
```python
# 1. Acquire
resource = acquire_resource()

try:
    # 2. Use
    use_resource(resource)
except Exception:
    # 3. Handle errors
    logger.error("Resource usage failed", exc_info=True)
    raise
finally:
    # 4. Always cleanup
    release_resource(resource)
```

### **13.3 Error Handling Pattern**

**Always follow:**
```python
try:
    # Attempt operation
    result = operation()
except SpecificError as e:
    # Handle specific error
    logger.error("Operation failed", extra={"error": str(e)})
    raise YourSpecificException(...) from e
except Exception as e:
    # Log unexpected errors
    logger.error("Unexpected error", exc_info=True)
    raise
```

### **13.4 Async Pattern**

**Always follow:**
```python
async def operation_async(self) -> Dict:
    """Async version of operation."""
    try:
        # I/O-bound work here
        result = await external_async_call()
        return result
    except TimeoutError as e:
        logger.error("Operation timed out", exc_info=True)
        raise
```

---

## 14. Code Style Enforcement

### **14.1 Linting Configuration (.flake8)**

```
[flake8]
max-line-length = 100
exclude = .git,__pycache__,venv,tests
ignore = E203,W503
per-file-ignores =
    __init__.py:F401
```

### **14.2 Type Checking (pyproject.toml)**

```
[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
```

### **14.3 Pre-commit Hooks (.pre-commit-config.yaml)**

```
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.7.0
    hooks:
      - id: mypy
        additional_dependencies: ['types-all']
```

---

## 15. Consistency Checklist for Coding Agent

### **Before Implementation**

- [ ] Review module plan in detail
- [ ] Understand all public interfaces
- [ ] Identify all error cases
- [ ] Plan logging strategy
- [ ] Plan test strategy

### **During Implementation**

- [ ] Follow naming conventions strictly
- [ ] Add type hints to all functions
- [ ] Write docstrings (Google style)
- [ ] Log at all layer boundaries
- [ ] Handle all error cases explicitly
- [ ] Write tests alongside code
- [ ] Keep functions under 30 lines
- [ ] Use dependency injection

### **After Implementation**

- [ ] Pass mypy type checking
- [ ] Pass ruff linting
- [ ] Pass all tests
- [ ] Review against checklist
- [ ] Update documentation
- [ ] Create detailed commit message

---

## 16. Quick Reference

### **Type Hints Quick Reference**

```python
def func(
    a: str,                           # String
    b: int,                           # Integer
    c: Optional[str] = None,          # Optional string
    d: List[str] = None,              # List of strings
    e: Dict[str, int] = None,         # Dict (str -> int)
    f: Tuple[int, str] = None,        # Tuple (int, str)
    g: Union[int, str] = None,        # Either int or str
    h: Callable[[int], str] = None,   # Function (int -> str)
) -> Dict[str, Any]:
    pass
```

### **Exception Handling Quick Reference**

```python
try:
    operation()
except SpecificError as e:
    logger.error("Specific error", exc_info=True)
    raise YourException(...) from e
except (Error1, Error2):
    logger.error("Multiple error types", exc_info=True)
    raise
except Exception:
    logger.error("Unexpected error", exc_info=True)
    raise
finally:
    cleanup()
```

### **Logging Quick Reference**

```python
logger.debug("Debug info", extra={"key": "value"})
logger.info("Normal operation", extra={"event": "started"})
logger.warning("Warning", extra={"warn": "something"})
logger.error("Error occurred", extra={"error": "details"}, exc_info=True)
logger.critical("Critical issue", extra={"severity": "high"})
```

---

## Enforcement

**All code must pass:**
1. ✓ Black (formatting)
2. ✓ Ruff (linting)
3. ✓ MyPy (type checking)
4. ✓ Pytest (unit tests > 80% coverage)
5. ✓ Code review against this checklist

**Automated in CI/CD:**
- Pre-commit hooks
- GitHub Actions
- Coverage reports
- Type checking

---

**Standards Version:** 1.0  
**Last Updated:** 2025-10-30  
**Apply To:** All modules, maintained continuously
