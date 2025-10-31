from __future__ import annotations

from pathlib import Path
from typing import Any, List, Optional

from agent_lib.config import AgentConfig, ConfigParser
from .base import BaseAgent
from .factory import AgentFactory
from .components.llm_factory import LLMFactory
from .components.tool_factory import ToolFactory


class AgentBuildError(Exception):
    pass


class AgentValidationError(Exception):
    pass


class AgentBuilder:
    def __init__(self, config: AgentConfig) -> None:
        self.config = config
        self._llm: Optional[Any] = None
        self._tools: Optional[List[Any]] = None
        self._checkpointer: Optional[Any] = None
        self._prompts: Optional[dict] = None

    @classmethod
    def from_config(cls, config: AgentConfig | str | Path, **overrides: Any) -> "AgentBuilder":
        if isinstance(config, (str, Path)):
            parser = ConfigParser()
            cfg = parser.load_from_file(str(config))
        else:
            cfg = config
        if overrides:
            cfg = cfg.model_copy(update=overrides)
        return cls(cfg)

    @classmethod
    def quick_build(cls, config_path: str | Path) -> BaseAgent:
        return (
            cls.from_config(config_path)
            .with_llm()
            .with_tools()
            .with_state()
            .with_prompts()
            .build()
        )

    def with_llm(self, llm: Optional[Any] = None) -> "AgentBuilder":
        if llm is None:
            self._llm = LLMFactory.create(self.config.llm)
        else:
            self._llm = llm
        return self

    def with_tools(self, tools: Optional[List[Any]] = None) -> "AgentBuilder":
        if tools is None:
            self._tools = ToolFactory.create_all(self.config.tools)
        else:
            self._tools = tools
        return self

    def with_state(self, checkpointer: Optional[Any] = None) -> "AgentBuilder":
        # Placeholder for future: create checkpointer based on state config
        self._checkpointer = checkpointer
        return self

    def with_prompts(self, prompts: Optional[dict] = None) -> "AgentBuilder":
        self._prompts = prompts or {"system": self.config.prompts.system}
        return self

    def build(self) -> BaseAgent:
        self._validate_build_ready()
        factory = AgentFactory.get_factory(self.config.type)
        agent = factory.create(
            config=self.config,
            llm=self._llm,
            tools=self._tools or [],
            checkpointer=self._checkpointer,
            prompts=self._prompts or {},
        )
        return agent

    def _validate_build_ready(self) -> None:
        if self._llm is None:
            raise AgentBuildError("LLM not configured. Call with_llm() first.")
        if self.config.type == "react" and (self._tools is None or len(self._tools) == 0):
            raise AgentBuildError("ReAct agents require tools. Call with_tools() first.")


