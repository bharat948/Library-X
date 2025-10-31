from pydantic import BaseModel, Field
from typing import Dict, Any


class AgentConfig(BaseModel):
    """
    Type-safe configuration for agents.
    """
    agent_name: str = Field(..., min_length=1)
    description: str = Field("", max_length=255)
    version: str = Field("0.1.0")
    state_schema: Dict[str, Any]
    nodes: list
    edges: list
    entry_point: str = Field(..., min_length=1)
    exit_points: list = Field(default_factory=list)
    checkpointer_config: Dict[str, Any] = Field(default_factory=dict)
    recursion_limit: int = Field(25, gt=0)
    timeout: int = Field(300, gt=0)
    retry_policy: Dict[str, Any] = Field(default_factory=dict)
    cache_policy: Dict[str, Any] = Field(default_factory=dict)
