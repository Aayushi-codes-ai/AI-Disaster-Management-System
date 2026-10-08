
from pydantic import BaseModel

from app.agents.llm.factory import create_llm_provider


class GeminiTestResponse(BaseModel):
    status: str
    message: str


if __name__ == "__main__":
    provider = create_llm_provider()

    result = provider.generate(
        system_prompt=(
            "You are a connectivity test. "
            "Return only a JSON object with status and message fields."
        ),
        user_prompt=(
            'Return {"status": "ok", '
            '"message": "Gemini connected successfully"}.'
        ),
        response_schema=GeminiTestResponse,
    )

    print("Gemini connection successful!")
    print(result.model_dump_json(indent=2))