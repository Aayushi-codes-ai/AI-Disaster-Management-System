
from app.agents.llm.huggingface import HuggingFaceLLMProvider
from app.agents.llm.ollama import OllamaLLMProvider
from app.agents.llm.gemini import GeminiLLMProvider
from app.agents.llm.provider import LLMProvider, LLMProviderError
from app.core.config import Settings, settings


def create_llm_provider(config: Settings = settings) -> LLMProvider:
    """Create the configured LLM provider without exposing provider details to agents."""
    provider = config.LLM_PROVIDER.strip().lower()

    if provider == "huggingface":
        if not config.HF_TOKEN.strip():
            raise LLMProviderError(
                "HF_TOKEN is required when LLM_PROVIDER=huggingface."
            )
        return HuggingFaceLLMProvider(
            model_name=config.LLM_MODEL_NAME,
            api_key=config.HF_TOKEN,
            base_url=config.HF_BASE_URL,
            provider=config.HF_PROVIDER,
            provider_policy=config.HF_PROVIDER_POLICY,
            timeout_seconds=config.LLM_TIMEOUT_SECONDS,
        )

    if provider == "ollama":
        return OllamaLLMProvider(
            model_name=config.LLM_MODEL_NAME,
            base_url=config.OLLAMA_BASE_URL,
            timeout_seconds=config.LLM_TIMEOUT_SECONDS,
        )

    if provider == "gemini":
        if not config.GEMINI_API_KEY.strip():
            raise LLMProviderError(
                "GEMINI_API_KEY is required when LLM_PROVIDER=gemini."
            )
        return GeminiLLMProvider(
            model_name=config.GEMINI_MODEL_NAME,
            api_key=config.GEMINI_API_KEY,
            timeout_seconds=config.LLM_TIMEOUT_SECONDS,
        )

    raise LLMProviderError(
        f"Unsupported LLM_PROVIDER={config.LLM_PROVIDER!r}. "
        "Expected 'huggingface', 'ollama', or 'gemini'."
    )