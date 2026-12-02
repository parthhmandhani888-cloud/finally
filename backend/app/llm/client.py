"""LLM client: LiteLLM -> OpenRouter (Cerebras) with structured output, or the mock."""

import os

os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")  # skip startup network fetch

from litellm import acompletion  # noqa: E402

from app.llm.mock import mock_response  # noqa: E402
from app.llm.schema import ChatResponse  # noqa: E402

MODEL = "openrouter/openai/gpt-oss-120b"
EXTRA_BODY = {
    "provider": {"order": ["cerebras"], "allow_fallbacks": False, "require_parameters": True}
}
TIMEOUT_SECONDS = 30


class LLMError(Exception):
    """The LLM could not produce a usable response."""


async def call_llm(messages: list[dict]) -> ChatResponse:
    """Get a structured reply for the conversation; raise LLMError on any failure."""
    if os.environ.get("LLM_MOCK", "").lower() == "true":
        return mock_response(messages[-1]["content"])
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise LLMError("OPENROUTER_API_KEY is not configured")
    try:
        response = await acompletion(
            model=MODEL,
            messages=messages,
            response_format=ChatResponse,
            reasoning_effort="low",
            extra_body=EXTRA_BODY,
            timeout=TIMEOUT_SECONDS,
        )
        return ChatResponse.model_validate_json(response.choices[0].message.content)
    except Exception as e:
        raise LLMError(f"LLM request failed: {e}") from e
