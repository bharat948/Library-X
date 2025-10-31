from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, AsyncIterator, Iterator, List, Optional, Protocol, TypeVar

from agent_lib.config.schema import AgentConfig


StateT = TypeVar("StateT")


class AgentProtocol(Protocol[StateT]):
    def invoke(self, input: str | dict, config: Optional[dict] = None) -> dict:  # pragma: no cover - interface only
        ...

    async def ainvoke(self, input: str | dict, config: Optional[dict] = None) -> dict:  # pragma: no cover - interface only
        ...

    def stream(self, input: str | dict, config: Optional[dict] = None) -> Iterator[dict]:  # pragma: no cover - interface only
        ...

    async def astream(self, input: str | dict, config: Optional[dict] = None) -> AsyncIterator[dict]:  # pragma: no cover - interface only
        ...

    @property
    def graph(self) -> Any:  # CompiledGraph from langgraph
        ...


class BaseAgent(ABC):
    def __init__(
        self,
        config: AgentConfig,
        llm: Any,
        tools: List[Any],
        checkpointer: Optional[Any] = None,
    ) -> None:
        self.config = config
        self.llm = llm
        self.tools = tools
        self.checkpointer = checkpointer
        self._graph: Optional[Any] = None

    @abstractmethod
    def _build_graph(self) -> Any:
        ...

    @property
    def graph(self) -> Any:
        if self._graph is None:
            self._graph = self._build_graph()
        return self._graph

    def invoke(self, input: str | dict, **kwargs: Any) -> dict:
        return self.graph.invoke(input, **kwargs)


