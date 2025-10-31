from __future__ import annotations

from typing import Any, List, Optional

from agent_lib.config.schema import AgentConfig
from ..base import BaseAgent


class ReactAgent(BaseAgent):
    def __init__(
        self,
        config: AgentConfig,
        llm: Any,
        tools: List[Any],
        checkpointer: Optional[Any] = None,
        prompts: Optional[dict] = None,
    ) -> None:
        super().__init__(config, llm, tools, checkpointer)
        self.prompts = prompts or {}

    def _build_graph(self) -> Any:
        try:
            from langgraph.prebuilt import create_react_agent
        except Exception as e:  # pragma: no cover - import guard
            raise RuntimeError("langgraph not installed") from e

        system = self.prompts.get("system")
        return create_react_agent(
            model=self.llm,
            tools=self.tools,
            checkpointer=self.checkpointer,
            state_modifier=system,
            interrupt_before=None,
            interrupt_after=None,
        )


