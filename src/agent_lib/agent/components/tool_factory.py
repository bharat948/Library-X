from __future__ import annotations

from importlib import import_module
from typing import Any, List

from agent_lib.config.schema import MCPToolConfig, PythonToolConfig, ToolConfig


def import_from_string(import_string: str) -> Any:
    module_path, _, attr = import_string.partition(":")
    module = import_module(module_path)
    return getattr(module, attr)


class ToolFactory:
    @classmethod
    def create_all(cls, tool_configs: List[ToolConfig]) -> List[Any]:
        tools: List[Any] = []
        for cfg in tool_configs:
            created = cls.create(cfg)
            tools.extend(created if isinstance(created, list) else [created])
        return tools

    @classmethod
    def create(cls, config: ToolConfig) -> Any | List[Any]:
        if config.type == "mcp":
            return cls._create_mcp_tools(config)  # type: ignore[arg-type]
        if config.type == "python":
            return cls._create_python_tool(config)  # type: ignore[arg-type]
        raise NotImplementedError(f"Unsupported tool type: {config.type}")

    @staticmethod
    def _create_mcp_tools(config: MCPToolConfig) -> List[Any]:
        # Placeholder: would connect to MCP gateway and discover tools
        # For now, return an empty list to allow building without MCP
        return []

    @staticmethod
    def _create_python_tool(config: PythonToolConfig) -> Any:
        try:
            from langchain.tools import tool
        except Exception as e:  # pragma: no cover - import guard
            raise RuntimeError("langchain not installed") from e
        func = import_from_string(config.import_string)
        if not hasattr(func, "is_tool"):
            func = tool(func)
        return func


