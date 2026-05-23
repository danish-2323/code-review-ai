import logging
from config import settings
from services.gemini_service import call_gemini
from services.groq_service import call_groq

logger = logging.getLogger(__name__)

_PROVIDERS = {
    "gemini": call_gemini,
    "groq":   call_groq,
}


async def call_ai(system_prompt: str, user_prompt: str) -> tuple[str, str]:
    """
    Call the primary AI provider; fall back to the secondary on failure.
    Returns (response_text, provider_name_used).
    """
    primary  = settings.PRIMARY_AI.lower()
    fallback = settings.FALLBACK_AI.lower()

    primary_fn  = _PROVIDERS.get(primary)
    fallback_fn = _PROVIDERS.get(fallback)

    if primary_fn is None:
        raise ValueError(f"Unknown PRIMARY_AI provider: {primary!r}")

    # ── Try primary ────────────────────────────────────────────────────────
    try:
        logger.info(f"Routing AI call to primary provider: {primary}")
        text = await primary_fn(system_prompt, user_prompt)
        return text, primary
    except Exception as primary_error:
        logger.warning(
            f"Primary provider ({primary}) failed: {primary_error}. "
            f"Falling back to {fallback}."
        )

    # ── Try fallback ───────────────────────────────────────────────────────
    if fallback_fn is None:
        raise ValueError(f"Unknown FALLBACK_AI provider: {fallback!r}")

    try:
        logger.info(f"Routing AI call to fallback provider: {fallback}")
        text = await fallback_fn(system_prompt, user_prompt)
        return text, fallback
    except Exception as fallback_error:
        logger.error(
            f"Fallback provider ({fallback}) also failed: {fallback_error}."
        )
        raise RuntimeError(
            f"Both AI providers failed. Primary: {primary_error}. "
            f"Fallback: {fallback_error}."
        ) from fallback_error
