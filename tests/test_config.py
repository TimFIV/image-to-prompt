import pytest
from prompt_card.config import AppConfig

def test_default_config():
    config = AppConfig()
    assert config.base_url == ""
    assert config.api_key == ""
    assert config.model == ""

def test_save_and_load(tmp_path, monkeypatch):
    monkeypatch.setattr("prompt_card.config.CONFIG_DIR", tmp_path)
    monkeypatch.setattr("prompt_card.config.CONFIG_FILE", tmp_path / "config.json")
    config = AppConfig(base_url="http://localhost:8080/v1", api_key="test-key", model="gpt-4o")
    config.save()
    loaded = AppConfig.load()
    assert loaded.base_url == "http://localhost:8080/v1"
    assert loaded.api_key == "test-key"
    assert loaded.model == "gpt-4o"
