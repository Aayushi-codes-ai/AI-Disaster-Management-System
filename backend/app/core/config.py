

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = ""
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    LLM_PROVIDER: str = "huggingface"
    LLM_MODEL_NAME: str = "Qwen/Qwen2.5-1.5B-Instruct"
    LLM_FALLBACK_MODEL_NAME: str = "Qwen/Qwen2.5-0.5B-Instruct"

    HF_TOKEN: str = ""

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL_NAME: str = "gemini-2.5-flash"
    HF_BASE_URL: str = "https://router.huggingface.co/v1"
    HF_PROVIDER: str = ""
    HF_PROVIDER_POLICY: str = "fastest"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_TIMEOUT_SECONDS: float = 120.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
