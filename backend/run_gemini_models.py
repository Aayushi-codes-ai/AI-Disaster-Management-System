import httpx
from app.core.config import settings

if not settings.GEMINI_API_KEY.strip():
    raise SystemExit("Gemini API key is missing.")

url = "https://generativelanguage.googleapis.com/v1beta/models"

try:
    response = httpx.get(
        url,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        timeout=30.0,
    )

    print("HTTP status:", response.status_code)

    if response.is_success:
        models = response.json().get("models", [])
        supported = [
            model["name"]
            for model in models
            if "generateContent"
            in model.get("supportedGenerationMethods", [])
        ]

        print("Models supporting generateContent:")
        for name in supported:
            print("-", name)

        if not supported:
            print("No compatible models were listed.")
    else:
        print("API response:", response.text[:1000])

except httpx.HTTPError as exc:
    print("Network error:", str(exc))