import time
from dataclasses import dataclass

from openai import OpenAI

from app.config import get_required_env


@dataclass
class ModelResponse:
    text: str
    model: str
    latency_ms: float


class ModelClient:
    """Shared client for calling an LLM through OpenRouter."""

    def __init__(self) -> None:
        self.api_key = get_required_env("OPENROUTER_API_KEY")
        self.model = get_required_env("OPENROUTER_MODEL")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://openrouter.ai/api/v1",
        )

    def generate(self, prompt: str) -> ModelResponse:
        """Send a prompt and return text with basic metadata."""

        start_time = time.perf_counter()

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        latency_ms = (time.perf_counter() - start_time) * 1000

        return ModelResponse(
            text=response.choices[0].message.content or "",
            model=response.model or self.model,
            latency_ms=latency_ms,
        )