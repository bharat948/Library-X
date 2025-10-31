import os
import tempfile
import yaml
import json
import toml

import pytest
from agent_lib.config.loader import ConfigLoader

@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    monkeypatch.delenv("AGENT_LIB_TEST__VALUE", raising=False)
    yield

def test_load_yaml_file(tmp_path):
    data = {"key": "value"}
    file = tmp_path / "config.yaml"
    file.write_text(yaml.safe_dump(data))
    loader = ConfigLoader()
    result = loader.load_file(str(file))
    assert result == data

def test_load_json_file(tmp_path):
    data = {"foo": 123}
    file = tmp_path / "config.json"
    file.write_text(json.dumps(data))
    loader = ConfigLoader()
    result = loader.load_file(str(file))
    assert result == data

def test_load_toml_file(tmp_path):
    data = {"bar": {"baz": True}}
    file = tmp_path / "config.toml"
    file.write_text(toml.dumps(data))
    loader = ConfigLoader()
    result = loader.load_file(str(file))
    assert result == data

def test_load_from_env(monkeypatch):
    monkeypatch.setenv("AGENT_LIB_TEST__VALUE", "hello")
    loader = ConfigLoader()
    env_config = loader.load_from_env("AGENT_LIB_")
    assert env_config["test"]["value"] == "hello"

def test_merge_configs_override():
    loader = ConfigLoader()
    a = {"x": 1, "y": 2}
    b = {"y": 3, "z": 4}
    merged = loader.merge_configs(a, b)
    assert merged == {"x": 1, "y": 3, "z": 4}
