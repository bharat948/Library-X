from __future__ import annotations

import yaml

from agent_lib.agent.factory import AgentFactory
from agent_lib.agent.builder import AgentBuilder
from agent_lib.agent.components.tool_factory import ToolFactory


def test_factory_registry_contains_react():
    assert "react" in AgentFactory.list_types()


def test_tool_factory_python_tool_creation(monkeypatch):
    # Avoid langchain dependency by patching implementation
    def fake_create(cfg):
        return lambda x: x

    monkeypatch.setattr(ToolFactory, "_create_python_tool", staticmethod(fake_create))
    tool = ToolFactory.create(
        type("Cfg", (), {"import_string": "tests.agent.dummy_tools:echo", "type": "python"})
    )
    assert callable(tool)


def test_builder_build_with_patched_graph(monkeypatch, tmp_path):
    # Minimal config with one python tool
    config = {
        "version": "1.0",
        "name": "react-agent",
        "type": "react",
        "llm": {"provider": "openai", "model": "gpt-4o-mini"},
        "tools": [
            {
                "name": "echo",
                "type": "python",
                "import_string": "tests.agent.dummy_tools:echo",
                "module_path": "tests.agent.dummy_tools",
                "function_name": "echo",
            }
        ],
        "state": {"type": "memory"},
        "behavior": {"max_iterations": 1},
        "prompts": {"system": "You are test."},
    }

    p = tmp_path / "cfg.yaml"
    p.write_text(yaml.safe_dump(config))

    # Patch create_react_agent to return a stub with invoke
    class DummyGraph:
        def invoke(self, input, **kwargs):
            return {"ok": True}

    def fake_create_react_agent(**kwargs):
        return DummyGraph()

    import langgraph.prebuilt as lg_prebuilt
    monkeypatch.setattr(lg_prebuilt, "create_react_agent", fake_create_react_agent, raising=True)

    # Also ensure ToolFactory doesn't require langchain in this test path
    monkeypatch.setattr(ToolFactory, "_create_python_tool", staticmethod(lambda cfg: lambda x: x))

    agent = (
        AgentBuilder.from_config(str(p))
        .with_llm(llm=object())
        .with_tools()  # will create python tool
        .with_state()
        .with_prompts()
        .build()
    )

    assert hasattr(agent, "invoke")
    assert agent.invoke({}) == {"ok": True}


