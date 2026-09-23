import httpx
import pytest
from pydantic import BaseModel

from app.agents.llm.huggingface import HuggingFaceLLMProvider
from app.agents.llm.ollama import OllamaLLMProvider
from app.agents.llm.provider import LLMProviderError, LLMResponseError
from app.core.config import Settings
from app.schemas.agent_schemas import AgentPriority, AgentResult, AgentStatus


def sample_result() -> dict:
    return {
        "incident_id": 42,
        "agent": "test",
        "status": "SUCCESS",
        "priority": "HIGH",
        "recommendation": "Send rescue team.",
        "required_resources": ["rescue_team"],
        "confidence": 0.9,
    }


def make_client(payload: dict, status_code: int = 200) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code, json=payload)

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_huggingface_provider_initialization() -> None:
    provider = HuggingFaceLLMProvider(
        model_name="Qwen/Qwen2.5-1.5B-Instruct",
        api_key="test-token",
    )

    assert provider.model_name == "Qwen/Qwen2.5-1.5B-Instruct"
    assert provider.routed_model_name == "Qwen/Qwen2.5-1.5B-Instruct:fastest"


def test_ollama_provider_initialization() -> None:
    provider = OllamaLLMProvider(model_name="qwen2.5:1.5b-instruct")

    assert provider.model_name == "qwen2.5:1.5b-instruct"
    assert provider.base_url == "http://localhost:11434"


def test_huggingface_successful_structured_generation() -> None:
    payload = {
        "choices": [
            {
                "message": {
                    "content": __import__("json").dumps(sample_result())
                }
            }
        ]
    }
    provider = HuggingFaceLLMProvider(
        model_name="Qwen/Qwen2.5-1.5B-Instruct",
        api_key="test-token",
        client=make_client(payload),
    )

    result = provider.generate(
        "You are a test agent.",
        "Analyze incident 42.",
        AgentResult,
    )

    assert isinstance(result, AgentResult)
    assert result.incident_id == 42
    assert result.confidence == 0.9


def test_ollama_successful_structured_generation() -> None:
    payload = {
        "message": {
            "content": __import__("json").dumps(sample_result())
        }
    }
    provider = OllamaLLMProvider(
        model_name="qwen2.5:1.5b-instruct",
        client=make_client(payload),
    )

    result = provider.generate(
        "You are a test agent.",
        "Analyze incident 42.",
        AgentResult,
    )

    assert isinstance(result, AgentResult)
    assert result.priority == AgentPriority.HIGH


def test_malformed_huggingface_json_raises_response_error() -> None:
    payload = {
        "choices": [{"message": {"content": "{not valid json"}}]
    }
    provider = HuggingFaceLLMProvider(
        model_name="Qwen/Qwen2.5-1.5B-Instruct",
        api_key="test-token",
        client=make_client(payload),
    )

    with pytest.raises(LLMResponseError):
        provider.generate("system", "user", AgentResult)


def test_malformed_ollama_json_raises_response_error() -> None:
    payload = {"message": {"content": "{not valid json"}}
    provider = OllamaLLMProvider(
        model_name="qwen2.5:1.5b-instruct",
        client=make_client(payload),
    )

    with pytest.raises(LLMResponseError):
        provider.generate("system", "user", AgentResult)


def test_schema_validation_failure_raises_response_error() -> None:
    invalid = sample_result()
    invalid["confidence"] = 2.0

    payload = {
        "choices": [
            {
                "message": {
                    "content": __import__("json").dumps(invalid)
                }
            }
        ]
    }
    provider = HuggingFaceLLMProvider(
        model_name="Qwen/Qwen2.5-1.5B-Instruct",
        api_key="test-token",
        client=make_client(payload),
    )

    with pytest.raises(LLMResponseError):
        provider.generate("system", "user", AgentResult)


def test_http_failure_raises_provider_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, json={"error": "service unavailable"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    provider = HuggingFaceLLMProvider(
        model_name="Qwen/Qwen2.5-1.5B-Instruct",
        api_key="test-token",
        client=client,
    )

    with pytest.raises(LLMProviderError):
        provider.generate("system", "user", AgentResult)


def test_provider_factory_requires_huggingface_token() -> None:
    from app.agents.llm.factory import create_llm_provider

    config = Settings(
        LLM_PROVIDER="huggingface",
        LLM_MODEL_NAME="Qwen/Qwen2.5-1.5B-Instruct",
        HF_TOKEN="",
    )

    with pytest.raises(LLMProviderError):
        create_llm_provider(config)


def test_provider_factory_creates_ollama_provider() -> None:
    from app.agents.llm.factory import create_llm_provider

    config = Settings(
        LLM_PROVIDER="ollama",
        LLM_MODEL_NAME="qwen2.5:1.5b-instruct",
    )

    provider = create_llm_provider(config)

    assert isinstance(provider, OllamaLLMProvider)


def test_provider_factory_rejects_unknown_provider() -> None:
    from app.agents.llm.factory import create_llm_provider

    config = Settings(LLM_PROVIDER="unknown")

    with pytest.raises(LLMProviderError):
        create_llm_provider(config)
