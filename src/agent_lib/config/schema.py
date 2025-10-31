from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, Field, ConfigDict, field_validator


class LLMConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True, frozen=False)

    provider: Literal["anthropic", "openai", "azure", "bedrock"]
    model: str
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=None, ge=1)
    api_key: Optional[str] = None
    kwargs: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("api_key")
    @classmethod
    def _strip_api_key(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        s = v.strip()
        return s or None


class ToolConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    name: str
    description: Optional[str] = None
    type: Literal["mcp", "python", "langchain", "custom"]


class MCPToolConfig(ToolConfig):
    servers: List[str] = Field(default_factory=list)
    gateway_url: str
    transport: Literal["stdio", "sse", "streaming"] = "sse"
    auth: Optional[Dict[str, Any]] = None


class PythonToolConfig(ToolConfig):
    module_path: str
    function_name: str
    import_string: str


ToolConfigUnion = Union[MCPToolConfig, PythonToolConfig, ToolConfig]


class StateConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["memory", "sqlite", "postgres", "redis"] = "memory"
    connection_string: Optional[str] = None
    checkpointer: bool = False
    thread_id: Optional[str] = None


class RetryPolicyConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_attempts: int = Field(2, ge=0, le=10)
    backoff_seconds: float = Field(1.0, ge=0)
    jitter: bool = True


class BehaviorConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_iterations: int = Field(10, ge=1, le=100)
    streaming: bool = False
    human_in_loop: bool = False
    timeout_seconds: Optional[int] = Field(default=None, ge=1, le=3600)
    retry_policy: RetryPolicyConfig = Field(default_factory=RetryPolicyConfig)


class PromptConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    system: str
    user_prefix: Optional[str] = None
    assistant_prefix: Optional[str] = None
    retry: Optional[str] = None
    templates: Dict[str, str] = Field(default_factory=dict)


class AgentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    version: str
    name: str
    type: Literal["react", "plan-execute", "reflection", "hierarchical"]
    llm: LLMConfig
    tools: List[ToolConfigUnion] = Field(default_factory=list)
    state: StateConfig = Field(default_factory=StateConfig)
    behavior: BehaviorConfig = Field(default_factory=BehaviorConfig)
    prompts: PromptConfig = Field(default_factory=lambda: PromptConfig(system=""))
    metadata: Optional[Dict[str, Any]] = None

    @field_validator("tools")
    @classmethod
    def _normalize_tools(cls, v: List[ToolConfigUnion]) -> List[ToolConfigUnion]:
        return v or []


