from ticket_triage.llm_config import load_llm_config


def test_default_ollama_configuration(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("OLLAMA_MODEL", raising=False)
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    monkeypatch.delenv("LLM_TEMPERATURE", raising=False)

    config = load_llm_config()

    assert config.provider == "ollama"
    assert config.model == "qwen3:4b"
    assert config.base_url == "http://localhost:11434"
    assert config.temperature == 0
    assert config.crewai_model == "ollama/qwen3:4b"


def test_environment_overrides(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_MODEL", "qwen3:1.7b")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434/")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.2")

    config = load_llm_config()

    assert config.model == "qwen3:1.7b"
    assert config.base_url == "http://localhost:11434"
    assert config.temperature == 0.2
