import json
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from app.agents.llm.provider import LLMProvider, LLMProviderError, LLMResponseError


class OllamaLLMProvider(LLMProvider):
    """LLMProvider implementation backed by a local Ollama HTTP server."""

    def __init__(self, model_name: str, base_url: str = "http://localhost:11434",
                 timeout_seconds: float = 120.0,
                 client: httpx.Client | None = None) -> None:
        if not model_name.strip():
            raise ValueError("model_name must not be empty")
        self.model_name = model_name
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._client = client

    def generate(self, system_prompt: str, user_prompt: str,
                 response_schema: type[BaseModel]) -> BaseModel:
        payload: dict[str, Any] = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "format": self.schema_to_json_schema(response_schema),
        }
        client = self._client
        close_client = client is None
        if client is None:
            client = httpx.Client(timeout=self.timeout_seconds)
        try:
            try:
                response = client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise LLMProviderError(f"Ollama request failed: {exc}") from exc

            try:
                content = response.json()["message"]["content"]
            except (ValueError, KeyError, TypeError) as exc:
                raise LLMResponseError(
                    "Ollama returned an invalid response envelope."
                ) from exc
            if not isinstance(content, str) or not content.strip():
                raise LLMResponseError("Ollama returned an empty model response.")
            try:
                structured_data = json.loads(content)
            except json.JSONDecodeError as exc:
                raise LLMResponseError(
                    "Ollama returned content that is not valid JSON."
                ) from exc
            try:
                return response_schema.model_validate(structured_data)
            except ValidationError as exc:
                raise LLMResponseError(
                    f"LLM response failed {response_schema.__name__} validation."
                ) from exc
        finally:
            if close_client:
                client.close()
