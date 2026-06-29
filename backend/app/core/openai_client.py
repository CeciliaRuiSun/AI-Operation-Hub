from openai import AsyncOpenAI

from app.core.config import settings


def get_openai_client() -> AsyncOpenAI | None:
    """Create the OpenAI async client, or return None for local fallback mode."""

    if not settings.openai_api_key:
        return None
    return AsyncOpenAI(api_key=settings.openai_api_key, max_retries=0, timeout=15.0)
