
import json
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from app.agents.llm.provider import (
    LLMProvider,
    LLMProviderError,
    LLMResponseError,
)


class HuggingFaceLLMProvider(LLMProvider):
    """Provider implementation for Hugging Face Inference Providers."""

    def __init__(
        self,
        model_name: str,
        api_key: str,
        base_url: str = "https://router.huggingface.co/v1",
        provider_policy: str = "fastest",
        timeout_seconds: float = 120.0,
        client: httpx.Client | None = None,
        provider: str = "",
    ) -> None:
        if not model_name.strip():
            raise ValueError("model_name must not be empty")

        if not api_key.strip():
            raise ValueError("api_key must not be empty")

        if provider_policy not in {"fastest", "cheapest", "preferred"}:
            raise ValueError(
                "provider_policy must be one of "
                "['cheapest', 'fastest', 'preferred']"
            )

        if provider and not provider.strip():
            raise ValueError("provider must not be blank when supplied")

        self.model_name = model_name
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.provider = provider.strip()
        self.provider_policy = provider_policy
        self.timeout_seconds = timeout_seconds
        self._client = client

    @property
    def routed_model_name(self) -> str:
        """Return the model identifier with explicit provider or routing policy."""
        if self.provider:
            return f"{self.model_name}:{self.provider}"

        return f"{self.model_name}:{self.provider_policy}"

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[BaseModel],
    ) -> BaseModel:
        response_format = {
            "type": "json_schema",
            "json_schema": {
                "name": response_schema.__name__,
                "schema": self.schema_to_json_schema(response_schema),
                "strict": True,
            },
        }

        payload: dict[str, Any] = {
            "model": self.routed_model_name,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            "stream": False,
            "response_format": response_format,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        client = self._client
        close_client = client is None

        if client is None:
            client = httpx.Client(timeout=self.timeout_seconds)

        try:
            try:
                response = client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()

            except httpx.HTTPError as exc:
                detail = ""

                if getattr(exc, "response", None) is not None:
                    try:
                        detail = f": {exc.response.text[:500]}"
                    except Exception:
                        pass

                raise LLMProviderError(
                    f"Hugging Face request failed{detail}"
                ) from exc

            try:
                content = response.json()["choices"][0]["message"]["content"]

            except (
                ValueError,
                KeyError,
                IndexError,
                TypeError,
            ) as exc:
                raise LLMResponseError(
                    "Hugging Face returned an invalid response envelope."
                ) from exc

            if not isinstance(content, str) or not content.strip():
                raise LLMResponseError(
                    "Hugging Face returned an empty model response."
                )

            try:
                structured_data = json.loads(content)

            except json.JSONDecodeError as exc:
                raise LLMResponseError(
                    "Hugging Face returned content that is not valid JSON."
                ) from exc

            try:
                return response_schema.model_validate(structured_data)

            except ValidationError as exc:
                raise LLMResponseError(
                    f"LLM response failed "
                    f"{response_schema.__name__} validation."
                ) from exc

        finally:
            if close_client:
                client.close()

