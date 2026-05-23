import logging
from groq import AsyncGroq
from config import settings

logger = logging.getLogger(__name__)

_client = AsyncGroq(api_key=settings.GROQ_API_KEY)

MODEL = "llama-3.3-70b-versatile"


async def call_groq(system_prompt: str, user_prompt: str) -> str:
    """Call Groq API with retry logic. Returns response text."""
    import asyncio

    max_retries = 3

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Groq attempt {attempt}/{max_retries}")
            response = await _client.chat.completions.create(
                model=MODEL,
                temperature=0.1,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_prompt},
                ],
            )
            return response.choices[0].message.content
        except Exception as e:
            err_str = str(e)
            if attempt == max_retries:
                logger.error(f"Groq failed after {max_retries} attempts: {e}")
                raise
            if "429" in err_str or "rate" in err_str.lower() or "quota" in err_str.lower():
                logger.warning(f"Groq rate limit — waiting 30s before attempt {attempt + 1}")
                await asyncio.sleep(30)
            else:
                logger.warning(f"Groq error: {e} — waiting 5s before attempt {attempt + 1}")
                await asyncio.sleep(5)
