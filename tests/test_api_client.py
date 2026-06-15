import json
import pytest
from unittest.mock import patch, MagicMock
from prompt_card.api_client import image_to_base64, normalize_url, analyze_image
from prompt_card.config import AppConfig

def test_image_to_base64(tmp_path):
    img = tmp_path / "test.png"
    img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
    mime, b64 = image_to_base64(str(img))
    assert mime == "image/png"
    assert isinstance(b64, str)
    assert len(b64) > 0

def test_normalize_url():
    assert normalize_url("http://localhost:8080/v1") == "http://localhost:8080/v1/chat/completions"
    assert normalize_url("http://localhost:8080/v1/") == "http://localhost:8080/v1/chat/completions"
    assert normalize_url("http://localhost:8080/v1/chat/completions") == "http://localhost:8080/v1/chat/completions"

@patch("prompt_card.api_client.requests.post")
def test_analyze_image(mock_post, tmp_path):
    img = tmp_path / "test.png"
    img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [{
            "message": {
                "content": json.dumps({
                    "zh": {"prompt": "测试中文提示词", "analysis": "测试分析"},
                    "en": {"prompt": "Test English prompt", "analysis": "Test analysis"},
                    "ja": {"prompt": "テスト日本語プロンプト", "analysis": "テスト分析"},
                    "zh_style_tags": ["标签1", "标签2", "标签3", "标签4"],
                    "en_style_tags": ["tag1", "tag2", "tag3", "tag4"],
                    "ja_style_tags": ["タグ1", "タグ2", "タグ3", "タグ4"],
                    "json_prompt": {"subject": "测试主体"},
                    "recreation_prompt": "Test recreation prompt",
                    "prompt_core": "Test core",
                    "negative_prompt": "Test negative"
                })
            }
        }]
    }
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response

    config = AppConfig(base_url="http://localhost:8080/v1", api_key="test", model="gpt-4o")
    result = analyze_image(str(img), config)

    assert result["zh"]["prompt"] == "测试中文提示词"
    assert result["en"]["prompt"] == "Test English prompt"
    assert len(result["zh_style_tags"]) == 4
