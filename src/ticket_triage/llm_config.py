import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class LLMConfig:
    provider: str
    model: str
    base_url: str
    temperature: float

    @property
    def crewai_model(self) -> str:
        return f"{self.provider}/{self.model}"


def load_llm_config() -> LLMConfig:
    provider = os.getenv("LLM_PROVIDER", "ollama").strip()
    model = os.getenv("OLLAMA_MODEL", "qwen3:4b").strip()
    base_url = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    ).rstrip("/")

    try:
        temperature = float(os.getenv("LLM_TEMPERATURE", "0"))
    except ValueError as error:
        raise ValueError("LLM_TEMPERATURE must be numeric") from error

    if provider != "ollama":
        raise ValueError(f"Unsupported LLM provider: {provider}")

    if not model:
        raise ValueError("OLLAMA_MODEL cannot be empty")

    if not 0 <= temperature <= 2:
        raise ValueError("LLM_TEMPERATURE must be between 0 and 2")

    return LLMConfig(
        provider=provider,
        model=model,
        base_url=base_url,
        temperature=temperature,
    )
