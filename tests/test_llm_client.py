from unittest.mock import patch

from ticket_triage.llm_client import build_llm
from ticket_triage.llm_config import LLMConfig


def test_build_llm_uses_local_ollama_configuration():
    config = LLMConfig(
        provider="ollama",
        model="qwen3:4b",
        base_url="http://localhost:11434",
        temperature=0,
    )

    with patch("ticket_triage.llm_client.LLM") as mock_llm:
        result = build_llm(config)

    mock_llm.assert_called_once_with(
        model="ollama/qwen3:4b",
        base_url="http://localhost:11434",
        temperature=0,
    )
    assert result is mock_llm.return_value
