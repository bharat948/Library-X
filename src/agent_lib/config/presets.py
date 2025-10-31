from __future__ import annotations

from typing import Any, Dict, List

from .schema import AgentConfig, LLMConfig, StateConfig, BehaviorConfig, PromptConfig


def _apply_overrides(config_dict: Dict[str, Any], overrides: Dict[str, Any]) -> Dict[str, Any]:
    # Support nested overrides via double-underscore path (e.g., llm__model)
    result = dict(config_dict)
    for key, value in overrides.items():
        parts = key.split("__")
        cursor = result
        for p in parts[:-1]:
            if p not in cursor or not isinstance(cursor[p], dict):
                cursor[p] = {}
            cursor = cursor[p]
        cursor[parts[-1]] = value
    return result


class ConfigPresets:
    REACT_AGENT: AgentConfig = AgentConfig(
        version="1.0",
        name="react-agent-template",
        type="react",
        llm=LLMConfig(provider="anthropic", model="claude-sonnet-4-5-20250929", temperature=0.7),
        tools=[],
        state=StateConfig(type="memory", checkpointer=True),
        behavior=BehaviorConfig(max_iterations=10, streaming=True, human_in_loop=False),
        prompts=PromptConfig(system="You are a helpful AI assistant using ReAct reasoning..."),
        metadata=None,
    )

    @classmethod
    def list_presets(cls) -> List[str]:
        return ["REACT_AGENT"]

    @classmethod
    def get_preset(cls, name: str, **overrides: Any) -> AgentConfig:
        preset = getattr(cls, name, None)
        if preset is None:
            raise ValueError(f"Unknown preset: {name}")
        data = preset.model_dump()
        if overrides:
            data = _apply_overrides(data, overrides)
        return AgentConfig.model_validate(data)

    @classmethod
    def save_preset(cls, name: str, config: AgentConfig) -> None:
        setattr(cls, name, config)


