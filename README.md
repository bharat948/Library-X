# Agent Library (Config-First LangGraph Agents)

## What this repo gives you overnight
- A config-first AgentConfig schema with env var resolution and presets
- An agent module with `AgentBuilder` and a registered ReAct agent type
- Clean separation between infra config and agent config
- Tests that verify config parsing, presets, and agent builder wiring

If you only read one section, read “Quickstart: From YAML to Agent”.

## Prerequisites
- Python 3.10+
- PowerShell or Bash
- Optional to run real LLMs: set `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`

## Install
```bash
python -m venv venv
# Linux/macOS
source venv/bin/activate
# Windows PowerShell
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Quickstart: From YAML to Agent
1) Create `config.yaml`:
```yaml
version: "1.0"
name: "react-demo"
type: "react"
llm:
  provider: "openai"
  model: "gpt-4o-mini"
tools:
  - name: "echo"
    type: "python"
    import_string: "tests.agent.dummy_tools:echo"  # replace with your tool
state:
  type: "memory"
behavior:
  max_iterations: 1
prompts:
  system: "You are a helpful assistant."
```

2) Build an agent in Python:
```python
from agent_lib.agent import AgentBuilder

agent = (
    AgentBuilder.from_config("config.yaml")
    .with_llm()        # Uses provider+model from YAML
    .with_tools()      # Loads tools from YAML (python/mcp)
    .with_state()      # Placeholder for checkpointers
    .with_prompts()    # Applies system prompt
    .build()
)

result = agent.invoke({"messages": [{"role": "user", "content": "hello"}]})
print(result)
```

3) Prefer presets? Start from code:
```python
from agent_lib.config import ConfigPresets
from agent_lib.agent import AgentBuilder

cfg = ConfigPresets.get_preset("REACT_AGENT", llm__model="gpt-4o-mini")
agent = (AgentBuilder.from_config(cfg)
         .with_llm()
         .with_tools()
         .with_state()
         .with_prompts()
         .build())
```

## Configuration: What’s available
- `src/agent_lib/config/schema.py`: Pydantic v2 models for `AgentConfig`:
  - `llm` (provider/model/temperature)
  - `tools` (python/mcp; extensible)
  - `behavior` (max_iterations, timeouts)
  - `prompts` (system, templates)
- Loading & env resolution:
  - `ConfigParser.load_from_file(path)` → resolves `${VAR}` and `${VAR:-default}`
  - `load_config(path)` convenience
- Presets: `ConfigPresets.get_preset("REACT_AGENT", llm__model="...")`
- Business validation: `validator_business.ConfigValidator().validate_all(cfg)`

## Agent module: How it’s wired
- `AgentBuilder`: orchestrates `.with_llm()`, `.with_tools()`, `.with_state()`, `.with_prompts()`, `.build()`
- `AgentFactory`: registry for agent types (ReAct is pre-registered)
- `types/react.py`: uses `langgraph.prebuilt.create_react_agent`
- `components/llm_factory.py`: instantiates LangChain chat models
- `components/tool_factory.py`: builds tools (python tools via import string)

Notes:
- OpenAI/Anthropic providers require API keys; for tests we patch external calls
- MCP tools are stubbed for now; real discovery integrates with the MCP module

## Running tests
PowerShell:
```powershell
$env:PYTHONPATH = "$pwd\src"; .\venv\Scripts\pytest.exe -q
```
You should see all tests pass (config + agent smoke tests).

## Troubleshooting
- ImportError `agent_lib`: ensure `PYTHONPATH=src` when running scripts/tests
- LangChain/LangGraph errors in tests: our tests monkeypatch heavy calls; if you want live LLMs, set provider API keys and remove monkeypatching
- Tool import fails: verify `import_string` is `module.sub:func` and module is on `PYTHONPATH`

## What to implement next
- CLI: `agent validate <path>`, `agent run <path>`
- MCP Gateway-backed tools
- Additional agent types: plan-execute, reflection, hierarchical
- Checkpointing/state backends
- File includes (`!include`) and references (`!ref`) in resolver

## Repository map
- `src/agent_lib/config/`: agent-centric config (schema, parser, resolver, presets)
- `src/agent_lib/agent/`: agent builder/factory/types (ReAct), LLM/tools components
- `src/agent_lib/integration/`: docker, mcp gateway (scaffolded separately)
- `tests/config/`: config unit tests
- `tests/agent/`: agent smoke tests and helper tools

