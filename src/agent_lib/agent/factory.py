from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from agent_lib.config.schema import AgentConfig
from .base import BaseAgent


class AgentMetadata:
    name: str
    description: str
    required_tools: List[str]
    supports_streaming: bool
    supports_human_in_loop: bool
    min_tools: int
    max_tools: Optional[int]


class AgentTypeFactory(ABC):
    @abstractmethod
    def create(
        self,
        config: AgentConfig,
        llm: Any,
        tools: List[Any],
        checkpointer: Optional[Any],
        prompts: Optional[dict],
    ) -> BaseAgent:
        ...

    @abstractmethod
    def get_metadata(self) -> AgentMetadata:
        ...


class AgentFactory:
    _factories: Dict[str, AgentTypeFactory] = {}

    @classmethod
    def register(cls, agent_type: str):
        def decorator(factory_class: type[AgentTypeFactory]):
            cls._factories[agent_type] = factory_class()
            return factory_class
        return decorator

    @classmethod
    def get_factory(cls, agent_type: str) -> AgentTypeFactory:
        if agent_type not in cls._factories:
            raise ValueError(f"Unknown agent type: {agent_type}")
        return cls._factories[agent_type]

    @classmethod
    def list_types(cls) -> List[str]:
        return list(cls._factories.keys())


@AgentFactory.register("react")
class ReactAgentFactory(AgentTypeFactory):
    def create(self, config, llm, tools, checkpointer, prompts) -> BaseAgent:
        from .types.react import ReactAgent
        return ReactAgent(
            config=config,
            llm=llm,
            tools=tools,
            checkpointer=checkpointer,
            prompts=prompts or {},
        )

    def get_metadata(self) -> AgentMetadata:
        md = AgentMetadata()
        md.name = "react"
        md.description = "Reasoning and Acting agent"
        md.required_tools = []
        md.supports_streaming = True
        md.supports_human_in_loop = True
        md.min_tools = 1
        md.max_tools = None
        return md


