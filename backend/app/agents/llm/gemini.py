
import json
from typing import Any

import httpx
from pydantic import BaseModel, ValidationError

from app.agents.llm.provider import (
    LLMProvider,
    LLMProviderError,
    LLMResponseError,
)


class GeminiLLMProvider(LLMProvider):
    """LLM provider backed by the Google Gemini API."""

    def __init__(
        self,
        model_name: str,
        api_key: str,
        timeout_seconds: float = 120.0,
        client: httpx.Client | None = None,
    ) -> None:
        if not model_name.strip():
            raise ValueError("model_name must not be empty")
        if not api_key.strip():
            raise ValueError("Gemini API key must not be empty")

        self.model_name = model_name
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds
        self._client = client

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type[BaseModel],
    ) -> BaseModel:
        payload: dict[str, Any] = {
            "systemInstruction": {
                "parts": [{"text": system_prompt}],
            },
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": user_prompt}],
                }
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
            },
        }

        headers = {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json",
        }

        client = self._client
        close_client = client is None

        if client is None:
            client = httpx.Client(timeout=self.timeout_seconds)

        try:
            try:
                response = client.post(
                    "https://generativelanguage.googleapis.com/"
                    f"v1beta/models/{self.model_name}:generateContent",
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
                    f"Gemini request failed{detail}"
                ) from exc

            try:
                data = response.json()
                content = data["candidates"][0]["content"]["parts"][0]["text"]
            except (ValueError, KeyError, IndexError, TypeError) as exc:
                raise LLMResponseError(
                    "Gemini returned an invalid or empty response envelope."
                ) from exc

            if not isinstance(content, str) or not content.strip():
                raise LLMResponseError(
                    "Gemini returned an empty model response."
                )

            try:
                structured_data = json.loads(content)
            except json.JSONDecodeError as exc:
                raise LLMResponseError(
                    "Gemini returned content that is not valid JSON."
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