from crewai import LLM

from ticket_triage.llm_config import LLMConfig, load_llm_config


def build_llm(config: LLMConfig | None = None) -> LLM:
    resolved_config = config or load_llm_config()

    return LLM(
        model=resolved_config.crewai_model,
        base_url=resolved_config.base_url,
        temperature=resolved_config.temperature,
    )
