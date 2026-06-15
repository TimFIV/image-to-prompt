import json
import pytest
from prompt_card.config import AppConfig
from prompt_card.api_client import REVERSE_PROMPT_SYSTEM

def test_prompt_system_is_valid_json_schema():
    assert '"zh"' in REVERSE_PROMPT_SYSTEM
    assert '"en"' in REVERSE_PROMPT_SYSTEM
    assert '"ja"' in REVERSE_PROMPT_SYSTEM
    assert '"json_prompt"' in REVERSE_PROMPT_SYSTEM
    assert '"negative_prompt"' in REVERSE_PROMPT_SYSTEM
    assert '"recreation_prompt"' in REVERSE_PROMPT_SYSTEM
    assert '"zh_style_tags"' in REVERSE_PROMPT_SYSTEM
    assert '"en_style_tags"' in REVERSE_PROMPT_SYSTEM
    assert '"ja_style_tags"' in REVERSE_PROMPT_SYSTEM

def test_config_roundtrip(tmp_path, monkeypatch):
    from prompt_card import config as cfg
    monkeypatch.setattr(cfg, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(cfg, "CONFIG_FILE", tmp_path / "config.json")
    c = AppConfig(base_url="http://test.com/v1", api_key="k", model="m")
    c.save()
    loaded = AppConfig.load()
    assert loaded.base_url == "http://test.com/v1"
