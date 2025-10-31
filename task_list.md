# Task List

## Phase 1: Initialization
- [x] Initialize Git repository
- [x] Create README.md
- [x] Create task_list.md

## Phase 2: Project Structure
- [ ] Create directories: `src/`, `tests/`, `docs/`, `docker/`
- [ ] Create package root: `src/agent_lib/__init__.py`

## Phase 3: Shared Modules
- [ ] Implement `shared/logging.py`
- [ ] Implement `shared/exceptions.py`
- [ ] Implement `shared/utils.py`

## Phase 4: Configuration Module
- [ ] Create `config/loader.py`
- [ ] Create `config/validator.py`
- [ ] Create `config/interpolator.py`
- [ ] Define `AgentLibConfig` in `config/models.py` or `config/schema.py`

## Phase 5: Core Agent Module
- [ ] Create `core/agent/agent.py`
- [ ] Create `core/agent/config.py`
- [ ] Create `core/agent/state.py`
- [ ] Create `core/agent/node_registry.py`
- [ ] Create `core/agent/graph_compiler.py`
- [ ] Create `core/agent/execution_engine.py`

## Phase 6: Integration Modules
### 6.1 MCP Gateway
- [ ] Create `integration/mcp_gateway/config.py`
- [ ] Create `integration/mcp_gateway/gateway.py`
- [ ] Create `integration/mcp_gateway/server_connector.py`
- [ ] Create `integration/mcp_gateway/protocol_handler.py`

### 6.2 Docker Manager
- [ ] Create `integration/docker/config.py`
- [ ] Create `integration/docker/manager.py`
- [ ] Create `integration/docker/lifecycle.py`
- [ ] Create `integration/docker/image_manager.py`

## Phase 7: API Module
- [ ] Create `api/server.py` (FastAPI application)
- [ ] Create `api/sdk.py` (Python SDK)
- [ ] Define routes in `api/routes/agents.py`, `api/routes/tools.py`

## Phase 8: Testing & CLI
- [ ] Create `testing/harness.py` and mocks in `testing/mocks.py`
- [ ] Create `cli/main.py` with Click commands
- [ ] Add example agents and configs under `examples/`

## Phase 9: CI/CD Setup
- [ ] Add GitHub Actions workflows for linting, type checking, and tests
- [ ] Add pre-commit hooks configuration
- [ ] Configure coverage reporting
