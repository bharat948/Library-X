# DEVELOPMENT_WORKFLOWS_AND_PATTERNS.md

# Advanced Development Workflows & Professional Patterns

## Purpose

This document outlines professional workflows, architectural patterns, and development techniques that ensure consistency, scalability, and maintainability. These patterns are proven across enterprise-grade systems and should be followed rigorously.

---

## 1. Module Development Workflow

### **1.1 Complete Module Development Cycle**

Each module follows this strict workflow:

```
Phase 1: Planning (2-3 hours)
  ├─ Review module plan in detail
  ├─ Understand all dependencies
  ├─ Map out public interfaces
  ├─ Identify all error cases
  └─ Plan test strategy

Phase 2: Structure (1-2 hours)
  ├─ Create module directory
  ├─ Create __init__.py with exports
  ├─ Create models.py with Pydantic models
  ├─ Create exceptions.py with custom exceptions
  ├─ Create main.py with primary classes
  └─ Create test files (empty)

Phase 3: Interfaces (2-3 hours)
  ├─ Define all Pydantic models
  ├─ Define all public class signatures
  ├─ Write comprehensive docstrings
  ├─ Add type hints to all methods
  └─ Create test fixtures

Phase 4: Implementation (4-6 hours)
  ├─ Implement core business logic
  ├─ Add logging at all boundaries
  ├─ Implement error handling
  ├─ Add performance considerations
  └─ Keep functions under 30 lines

Phase 5: Testing (3-4 hours)
  ├─ Write unit tests (happy path)
  ├─ Write unit tests (error paths)
  ├─ Write integration tests
  ├─ Achieve 80%+ coverage
  └─ Ensure all tests pass

Phase 6: Review (1-2 hours)
  ├─ Self-review against standards
  ├─ Run linters and type checkers
  ├─ Verify documentation
  ├─ Update CHANGELOG
  └─ Create pull request
```

### **1.2 Daily Development Checklist**

**Before Starting Work:**
- [ ] Pull latest changes from main branch
- [ ] Read relevant module plan
- [ ] Set up virtual environment
- [ ] Install dev dependencies

**During Development:**
- [ ] Run tests frequently (every 30 min)
- [ ] Check type hints with mypy
- [ ] Check linting with ruff
- [ ] Add logging as you code
- [ ] Write tests alongside code
- [ ] Keep commits small and logical

**Before Committing:**
- [ ] All tests pass locally
- [ ] No linting errors
- [ ] No type errors
- [ ] Coverage hasn't decreased
- [ ] Docstrings are complete
- [ ] Commit message is descriptive

---

## 2. Architectural Patterns

### **2.1 Dependency Injection Pattern**

**Why:** Enables testing, flexibility, and loose coupling.

**Pattern:**
```python
# ✓ GOOD: Dependencies injected via constructor
class AgentExecutor:
    def __init__(
        self,
        state_manager: StateManager,
        node_registry: NodeRegistry,
        logger: logging.Logger,
    ):
        self.state_manager = state_manager
        self.node_registry = node_registry
        self.logger = logger
    
    def execute(self, state: Dict) -> Dict:
        self.logger.info("Starting execution")
        # Use injected dependencies
        return self.state_manager.apply(...)


# Usage - can inject mocks for testing
class TestAgentExecutor:
    def test_execute(self):
        mock_state_manager = Mock()
        mock_registry = Mock()
        mock_logger = Mock()
        
        executor = AgentExecutor(
            mock_state_manager,
            mock_registry,
            mock_logger
        )
        
        result = executor.execute(test_state)
        assert result == expected


# ✗ BAD: Hard-coded dependencies
class BadAgentExecutor:
    def __init__(self):
        self.state_manager = StateManager()  # Hard to mock
        self.node_registry = NodeRegistry()   # Hard to mock
        self.logger = logging.getLogger()
```

### **2.2 Repository Pattern**

**Why:** Abstracts data access, enables testing, supports multiple backends.

**Pattern:**
```python
from abc import ABC, abstractmethod

class CheckpointRepository(ABC):
    """Abstract repository for checkpoint persistence."""
    
    @abstractmethod
    async def save(
        self,
        thread_id: str,
        step: int,
        state: Dict,
        metadata: Dict,
    ) -> str:
        pass
    
    @abstractmethod
    async def load(self, thread_id: str, step: int) -> Optional[Dict]:
        pass


class InMemoryCheckpointRepository(CheckpointRepository):
    """In-memory implementation for testing."""
    
    def __init__(self):
        self.checkpoints = {}
    
    async def save(self, thread_id, step, state, metadata):
        key = f"{thread_id}:{step}"
        self.checkpoints[key] = state
        return key
    
    async def load(self, thread_id, step):
        key = f"{thread_id}:{step}"
        return self.checkpoints.get(key)


class PostgresCheckpointRepository(CheckpointRepository):
    """PostgreSQL implementation for production."""
    
    async def save(self, thread_id, step, state, metadata):
        # SQL insert logic
        pass
    
    async def load(self, thread_id, step):
        # SQL select logic
        pass


# Usage - can swap implementations
async def test_with_memory():
    repo = InMemoryCheckpointRepository()
    agent = Agent(config, checkpoint_repo=repo)
    await agent.invoke(state)

async def deploy_with_postgres():
    repo = PostgresCheckpointRepository(connection_string)
    agent = Agent(config, checkpoint_repo=repo)
    await agent.invoke(state)
```

### **2.3 Strategy Pattern**

**Why:** Enables runtime selection of algorithms without changing code.

**Pattern:**
```python
from abc import ABC, abstractmethod

class RetryStrategy(ABC):
    """Strategy for retry logic."""
    
    @abstractmethod
    def should_retry(self, attempt: int, error: Exception) -> bool:
        pass
    
    @abstractmethod
    def get_delay_ms(self, attempt: int) -> int:
        pass


class ExponentialBackoffStrategy(RetryStrategy):
    """Retry with exponential backoff."""
    
    def __init__(self, base_ms: int = 100, max_ms: int = 30000):
        self.base_ms = base_ms
        self.max_ms = max_ms
    
    def should_retry(self, attempt: int, error: Exception) -> bool:
        if attempt >= 5:  # Max 5 attempts
            return False
        
        # Retry on transient errors
        return isinstance(error, (TimeoutError, ConnectionError))
    
    def get_delay_ms(self, attempt: int) -> int:
        delay = self.base_ms * (2 ** attempt)
        return min(delay, self.max_ms)


class NoRetryStrategy(RetryStrategy):
    """No retry - fail fast."""
    
    def should_retry(self, attempt: int, error: Exception) -> bool:
        return False
    
    def get_delay_ms(self, attempt: int) -> int:
        return 0


# Usage - select strategy at runtime
def invoke_tool(self, tool_name: str, params: Dict) -> Dict:
    strategy = ExponentialBackoffStrategy()  # Or NoRetryStrategy()
    
    for attempt in range(5):
        try:
            return self.gateway.invoke(tool_name, params)
        except Exception as e:
            if not strategy.should_retry(attempt, e):
                raise
            
            delay = strategy.get_delay_ms(attempt)
            time.sleep(delay / 1000)
```

### **2.4 Observer Pattern**

**Why:** Enables event-driven architecture and loose coupling.

**Pattern:**
```python
from abc import ABC, abstractmethod
from typing import Callable, List

class ExecutionObserver(ABC):
    """Observer for agent execution events."""
    
    @abstractmethod
    async def on_execution_started(self, agent_id: str) -> None:
        pass
    
    @abstractmethod
    async def on_node_started(self, agent_id: str, node_name: str) -> None:
        pass
    
    @abstractmethod
    async def on_node_completed(
        self,
        agent_id: str,
        node_name: str,
        duration_ms: float
    ) -> None:
        pass
    
    @abstractmethod
    async def on_execution_completed(
        self,
        agent_id: str,
        total_duration_ms: float
    ) -> None:
        pass


class MetricsObserver(ExecutionObserver):
    """Observer that collects metrics."""
    
    async def on_execution_started(self, agent_id: str) -> None:
        self.metrics.increment("execution_started", tags={"agent": agent_id})
    
    async def on_node_completed(self, agent_id, node_name, duration_ms):
        self.metrics.histogram(
            "node_execution_time_ms",
            duration_ms,
            tags={"agent": agent_id, "node": node_name}
        )


class LoggingObserver(ExecutionObserver):
    """Observer that logs events."""
    
    async def on_node_completed(self, agent_id, node_name, duration_ms):
        logger.info(
            "Node completed",
            extra={
                "agent_id": agent_id,
                "node_name": node_name,
                "duration_ms": duration_ms,
            }
        )


# Usage
class Agent:
    def __init__(self, config: AgentConfig):
        self.observers: List[ExecutionObserver] = []
    
    def subscribe(self, observer: ExecutionObserver) -> None:
        self.observers.append(observer)
    
    async def invoke(self, state: Dict) -> Dict:
        agent_id = self.config.agent_name
        
        for observer in self.observers:
            await observer.on_execution_started(agent_id)
        
        # ... execution logic ...
        
        for observer in self.observers:
            await observer.on_execution_completed(agent_id, total_time)


# Usage
agent = Agent(config)
agent.subscribe(MetricsObserver())
agent.subscribe(LoggingObserver())
result = agent.invoke(state)  # All observers notified
```

### **2.5 Circuit Breaker Pattern**

**Why:** Prevents cascading failures by failing fast.

**Pattern:**
```python
from enum import Enum
import time

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, reject all requests
    HALF_OPEN = "half_open"  # Testing if recovered


class CircuitBreaker:
    """Circuit breaker for external service calls."""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        timeout_seconds: int = 60,
        success_threshold: int = 2,
    ):
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.success_threshold = success_threshold
        
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
            else:
                raise CircuitBreakerOpen(
                    "Service is temporarily unavailable"
                )
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _should_attempt_reset(self) -> bool:
        return (
            time.time() - self.last_failure_time
            > self.timeout_seconds
        )
    
    def _on_success(self) -> None:
        self.failure_count = 0
        
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = CircuitState.CLOSED
    
    def _on_failure(self) -> None:
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN


# Usage
breaker = CircuitBreaker(failure_threshold=5, timeout_seconds=60)

def invoke_external_tool(tool_name: str, params: Dict) -> Dict:
    try:
        return breaker.call(
            self.gateway.invoke,
            tool_name,
            params
        )
    except CircuitBreakerOpen:
        logger.error("Circuit breaker open, tool temporarily unavailable")
        raise
```

---

## 3. Error Handling Workflows

### **3.1 Error Recovery Cascade**

```python
async def invoke_tool_with_recovery(
    self,
    tool_name: str,
    params: Dict,
) -> Dict:
    """Execute tool with layered recovery strategies."""
    
    # Try 1: Direct invocation
    try:
        return await self.gateway.invoke(tool_name, params)
    except SpecificToolError as e:
        logger.error("Tool error", extra={"error": str(e)})
        # Attempt recovery...
    except NetworkError as e:
        logger.warning("Network error", extra={"error": str(e)})
        # Try recovery...
    except Exception as e:
        logger.critical("Unexpected error", exc_info=True)
        raise
    
    # Try 2: Retry with different server (if available)
    try:
        logger.info("Retrying with alternative server")
        return await self.gateway.invoke_with_fallback(tool_name, params)
    except Exception as e:
        logger.error("Fallback also failed", exc_info=True)
        # Try recovery...
    
    # Try 3: Return cached result (if available)
    cached = self.cache.get(f"{tool_name}:{hash(params)}")
    if cached is not None:
        logger.info("Using cached result")
        return cached
    
    # All recovery attempts failed
    raise ToolInvocationError(
        f"Failed to invoke {tool_name} after all recovery attempts"
    )
```

### **3.2 Error Classification**

```python
class ErrorSeverity(Enum):
    INFO = "info"           # Informational, not an error
    WARNING = "warning"     # Degraded but recoverable
    ERROR = "error"         # Operation failed, retryable
    CRITICAL = "critical"   # System failure, non-retryable


class ClassifiedError(AgentLibError):
    """Error with severity classification."""
    
    def __init__(
        self,
        message: str,
        severity: ErrorSeverity,
        **kwargs
    ):
        super().__init__(message, **kwargs)
        self.severity = severity
    
    def is_retryable(self) -> bool:
        return self.severity in (ErrorSeverity.WARNING, ErrorSeverity.ERROR)


# Usage
def classify_and_handle(error: Exception) -> None:
    if isinstance(error, TimeoutError):
        classified = ClassifiedError(
            "Request timed out",
            severity=ErrorSeverity.ERROR,  # Retryable
        )
    elif isinstance(error, ServiceDown):
        classified = ClassifiedError(
            "Service unavailable",
            severity=ErrorSeverity.CRITICAL,  # Not retryable
        )
    else:
        classified = ClassifiedError(
            str(error),
            severity=ErrorSeverity.ERROR,
        )
    
    if classified.is_retryable():
        retry_with_backoff()
    else:
        fail_fast()
```

---

## 4. Testing Patterns

### **4.1 Given-When-Then Pattern (BDD)**

```python
def test_agent_transitions_to_next_node_when_condition_met() -> None:
    # GIVEN: An agent with conditional routing
    config = AgentConfig.from_dict(AGENT_WITH_ROUTING)
    agent = Agent(config)
    initial_state = {"user_input": "calculate", "value": 10}
    
    # WHEN: The agent is invoked
    result = agent.invoke(initial_state)
    
    # THEN: It transitions to the math node
    assert result["node_executed"] == "math_node"
    assert result["result"] == 10
```

### **4.2 Fixture Composition**

```python
@pytest.fixture
def base_agent_config() -> Dict:
    """Basic agent config."""
    return {"agent_name": "test", "timeout_seconds": 30}


@pytest.fixture
def agent_with_tools(base_agent_config) -> Dict:
    """Agent config with tools."""
    config = base_agent_config.copy()
    config["nodes"] = [{"name": "tool_node", "type": "tool"}]
    return config


@pytest.fixture
def complex_agent(agent_with_tools) -> Dict:
    """Complex agent with multiple features."""
    config = agent_with_tools.copy()
    config["edges"] = [{"source": "start", "destination": "tool_node"}]
    return config


# Usage - compose fixtures
def test_complex_scenario(complex_agent):
    agent = Agent(AgentConfig.from_dict(complex_agent))
    # Test with fully configured agent
```

### **4.3 Parametrized Tests**

```python
@pytest.mark.parametrize("timeout_ms,expected_status", [
    (100, "timeout"),
    (1000, "success"),
    (5000, "success"),
])
def test_execution_with_different_timeouts(
    timeout_ms: int,
    expected_status: str,
) -> None:
    """Test agent behavior with various timeout values."""
    agent = Agent(config)
    result = agent.invoke(state, timeout_ms=timeout_ms)
    assert result["status"] == expected_status


@pytest.mark.parametrize("error_type", [
    TimeoutError,
    ConnectionError,
    ValueError,
])
def test_error_handling(error_type: Type[Exception]) -> None:
    """Test handling of various error types."""
    with pytest.raises(ProcessingError):
        invoke_with_error(error_type)
```

---

## 5. Logging Workflows

### **5.1 Structured Logging Pipeline**

```python
import structlog

# Configure structlog
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Usage - all logs are JSON with context
def invoke_agent(agent_id: str, state: Dict) -> Dict:
    logger.info(
        "agent_execution_started",
        agent_id=agent_id,
        state_keys=list(state.keys()),
        timestamp=datetime.utcnow().isoformat(),
    )
    
    try:
        result = agent.invoke(state)
        logger.info(
            "agent_execution_completed",
            agent_id=agent_id,
            duration_ms=elapsed,
            status="success",
        )
        return result
    except Exception as e:
        logger.error(
            "agent_execution_failed",
            agent_id=agent_id,
            error_type=type(e).__name__,
            error_message=str(e),
            exc_info=True,
        )
        raise
```

---

## 6. Performance Optimization Workflows

### **6.1 Performance Profiling Workflow**

```python
from cProfile import Profile
from pstats import Stats
import io

def profile_function(func: Callable) -> Callable:
    """Decorator for function profiling."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        profiler = Profile()
        profiler.enable()
        
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            profiler.disable()
            
            # Print profile stats
            stats = Stats(profiler, stream=io.StringIO())
            stats.sort_stats("cumulative")
            logger.info(f"Profile for {func.__name__}:\n{stats.print_stats()}")
    
    return wrapper


# Usage
@profile_function
def invoke_agent(state: Dict) -> Dict:
    return agent.invoke(state)


# Run and analyze bottlenecks
invoke_agent(test_state)
```

### **6.2 Caching Strategy**

```python
from functools import wraps
import hashlib
import json

def cache_with_ttl(ttl_seconds: int = 300):
    """Cache decorator with TTL."""
    def decorator(func: Callable) -> Callable:
        cache = {}
        timestamps = {}
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key
            key = hashlib.md5(
                json.dumps((args, kwargs), sort_keys=True).encode()
            ).hexdigest()
            
            # Check TTL
            if key in cache:
                age = time.time() - timestamps[key]
                if age < ttl_seconds:
                    logger.debug(f"Cache hit for {func.__name__}")
                    return cache[key]
            
            # Cache miss - execute and store
            result = func(*args, **kwargs)
            cache[key] = result
            timestamps[key] = time.time()
            return result
        
        return wrapper
    return decorator


# Usage
@cache_with_ttl(ttl_seconds=300)
def compile_agent_graph(config_hash: str) -> CompiledGraph:
    return expensive_compilation(config_hash)
```

---

## 7. Dependency Management Workflows

### **7.1 Dependency Version Strategy**

```
# For stable, production libraries (pin minor version)
pydantic>=2.1,<2.2  # Patch updates only

# For rapidly evolving libraries (pin major version)
langgraph>=0.2,<1.0  # Minor and patch updates

# For APIs that follow semver closely (flexible)
fastapi>=0.100,<1.0  # Any non-breaking change

Rationale:
- Pydantic: Minor releases can have breaking changes
- LangGraph: Still pre-1.0, breaking changes possible
- FastAPI: Strong semver adherence
```

---

## 8. Code Review Workflow

### **8.1 Self-Review Before PR**

```
Checklist - MUST PASS before submission:

□ FUNCTIONALITY
  □ Code implements spec from module plan
  □ Handles happy path correctly
  □ Handles all error cases
  □ Follows recovery strategies
  □ Meets performance targets

□ CODE QUALITY
  □ ruff passes (ruff check .)
  □ mypy passes (mypy .)
  □ Naming conventions followed
  □ Functions < 30 lines average
  □ Cyclomatic complexity < 10
  □ DRY principle applied

□ DOCUMENTATION
  □ All public APIs documented
  □ Complex logic explained
  □ Docstrings use Google style
  □ Type hints on all functions
  □ Examples provided for main flows

□ TESTING
  □ Unit tests pass (pytest)
  □ Integration tests pass
  □ Coverage > 80%
  □ No flaky tests
  □ Tests cover error paths

□ STANDARDS
  □ Matches coding standards
  □ Error handling complete
  □ Logging at boundaries
  □ No hardcoded values
  □ Dependencies injected

□ SECURITY
  □ All inputs validated
  □ No secrets in code
  □ Resource limits enforced
  □ No SQL injection possible
  □ Authentication checks in place

□ PERFORMANCE
  □ No O(n²) without reason
  □ Expensive ops cached
  □ Async for I/O ops
  □ No memory leaks
  □ Latency targets met
```

---

## 9. Release Workflows

### **9.1 Release Checklist**

```
1. Version Bump (Semantic Versioning)
   □ Update version in setup.py, __init__.py
   □ Update CHANGELOG.md
   □ Create version tag

2. Tests & Quality
   □ All tests pass
   □ Code coverage > 80%
   □ No linting errors
   □ No type errors

3. Documentation
   □ API docs updated
   □ README updated
   □ Migration guide (if breaking)
   □ Release notes written

4. Artifacts
   □ Build distribution (python -m build)
   □ Test install locally
   □ Build Docker image
   □ Push to registries

5. Validation
   □ Install from PyPI
   □ Run basic tests
   □ Verify Docker image works
   □ Test upgrade path

6. Release
   □ Push to PyPI (twine upload)
   □ Push Docker image
   □ Create GitHub release
   □ Announce in channels
```

---

## 10. Debugging Workflows

### **10.1 Systematic Debugging Process**

```
1. OBSERVE
   □ Gather error message and stack trace
   □ Identify error type (validation, timeout, etc.)
   □ Check logs for context
   □ Reproduce the issue

2. HYPOTHESIZE
   □ What's the most likely cause?
   □ What are alternative causes?
   □ What tests would confirm?

3. INVESTIGATE
   □ Add debug logging
   □ Check state at each step
   □ Verify assumptions
   □ Run isolated unit tests

4. FIX
   □ Implement minimal fix
   □ Add test to prevent regression
   □ Verify related code not affected

5. VERIFY
   □ Original issue resolved
   □ No new issues introduced
   □ All tests pass
   □ Performance not degraded

6. DOCUMENT
   □ Add comment explaining fix
   □ Update error handling docs
   □ Note in CHANGELOG
   □ Share learnings with team
```

---

## Summary: Professional Development Mindset

**Always Ask:**
- [ ] Does this follow the module plan?
- [ ] Is this code testable?
- [ ] Would I understand this in 6 months?
- [ ] What could go wrong here?
- [ ] Is there duplication I can remove?
- [ ] Is performance acceptable?
- [ ] Are errors handled properly?
- [ ] Is this secure?
- [ ] Can I reduce complexity?

**Before You're "Done":**
- [ ] Code review checklist passed
- [ ] All tests green
- [ ] Type hints complete
- [ ] Docstrings written
- [ ] Logging in place
- [ ] Performance verified
- [ ] Security reviewed
- [ ] Ready for production

**Professional Standards:**
- Consistency across all code
- High test coverage
- Comprehensive documentation
- Production-ready error handling
- Observable systems
- Secure by default
- Performance conscious
- Team-friendly code

---

**Document Version:** 1.0  
**Last Updated:** 2025-10-30  
**Applies To:** All modules and all developers
