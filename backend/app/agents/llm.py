"""
Chat model factory.

Every agent gets its model through `get_chat_model()` instead of
constructing a LangChain chat model directly, so switching providers
(or giving a specific agent a different model/temperature later) is a
one-place change. Prefers Gemini when configured, falls back to any
OpenAI-compatible endpoint.
"""

from functools import lru_cache

from app.config import get_settings
from app.core.exceptions import MeshPilotError


class LLMNotConfiguredError(MeshPilotError):
    error_code = "llm_not_configured"


@lru_cache
def get_chat_model(*, temperature: float = 0.2):
    settings = get_settings()

    if settings.GEMINI_API_KEY:
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            api_key=settings.GEMINI_API_KEY,
            temperature=temperature,
        )

    if settings.OPENAI_API_KEY:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model="gpt-4o-mini",
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
            temperature=temperature,
        )

    raise LLMNotConfiguredError(
        "No LLM provider configured. Set GEMINI_API_KEY or OPENAI_API_KEY."
    )
