from __future__ import annotations

import os
from typing import Any

from agent_lib.config.schema import LLMConfig


class LLMFactory:
    _providers = {
        "anthropic": "_create_anthropic",
        "openai": "_create_openai",
        "azure": "_create_azure",
        "bedrock": "_create_bedrock",
    }

    @classmethod
    def create(cls, config: LLMConfig) -> Any:
        method_name = cls._providers.get(config.provider)
        if not method_name:
            raise ValueError(f"Unknown provider: {config.provider}")
        method = getattr(cls, method_name)
        return method(config)

    @staticmethod
    def _create_anthropic(config: LLMConfig):
        try:
            from langchain_anthropic import ChatAnthropic
        except Exception as e:  # pragma: no cover - import guard
            raise RuntimeError("langchain-anthropic not installed") from e
        return ChatAnthropic(
            model=config.model,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            api_key=config.api_key or os.getenv("ANTHROPIC_API_KEY"),
            **config.kwargs,
        )

    @staticmethod
    def _create_openai(config: LLMConfig):
        try:
            from langchain_openai import ChatOpenAI
        except Exception as e:  # pragma: no cover - import guard
            raise RuntimeError("langchain-openai not installed") from e
        return ChatOpenAI(
            model=config.model,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            api_key=config.api_key or os.getenv("OPENAI_API_KEY"),
            **config.kwargs,
        )

    @staticmethod
    def _create_azure(config: LLMConfig):
        # Placeholder; typically uses Azure OpenAI client
        return LLMFactory._create_openai(config)

    @staticmethod
    def _create_bedrock(config: LLMConfig):
        # Placeholder; would integrate with AWS Bedrock LangChain wrappers
        raise NotImplementedError("Bedrock provider not yet implemented")


