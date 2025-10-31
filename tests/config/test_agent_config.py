from __future__ import annotations

import os
from pathlib import Path

import pytest

from agent_lib.config import (
    AgentConfig,
    ConfigParser,
    ConfigPresets,
    ConfigValidator,
)


def test_schema_basic_defaults():
    cfg = AgentConfig.model_validate(
        {
            "version": "1.0",
            "name": "a",
            "type": "react",
            "llm": {"provider": "anthropic", "model": "m"},
            "prompts": {"system": "sys"},
        }
    )
    assert cfg.behavior.max_iterations == 10
    assert cfg.state.type == "memory"


def test_parser_from_dict_env_resolution(monkeypatch):
    monkeypatch.setenv("MY_KEY", "secret")
    parser = ConfigParser()
    cfg = parser.load_from_dict(
        {
            "version": "1.0",
            "name": "a",
            "type": "react",
            "llm": {"provider": "anthropic", "model": "${MY_KEY}"},
            "prompts": {"system": "sys"},
        }
    )
    assert cfg.llm.model == "secret"


def test_parser_from_file_yaml(tmp_path):
    content = """
version: "1.0"
name: "a"
type: "react"
llm:
  provider: "anthropic"
  model: "m"
prompts:
  system: "sys"
"""
    p = tmp_path / "cfg.yaml"
    p.write_text(content)
    parser = ConfigParser()
    cfg = parser.load_from_file(p)
    assert cfg.name == "a"


def test_presets_override():
    cfg = ConfigPresets.get_preset("REACT_AGENT", llm__model="x")
    assert cfg.llm.model == "x"


def test_business_validator():
    cfg = ConfigPresets.get_preset("REACT_AGENT")
    results = ConfigValidator().validate_all(cfg)
    assert results.has_errors() is False


