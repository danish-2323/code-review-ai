import asyncio
import logging
import google.generativeai as genai
from config import settings

logger = logging.getLogger(__name__)

genai.configure(api_key=settings.GEMINI_API_KEY)

_model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    generation_config=genai.GenerationConfig(
        temperature=0.1,
        response_mime_type="application/json",
    ),
)


async def call_gemini(system_prompt: str, user_prompt: str) -> str:
    """Call Gemini API with retry logic. Returns response text."""
    combined_prompt = f"{system_prompt}\n\n{user_prompt}"
    max_retries = 3

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Gemini attempt {attempt}/{max_retries}")
            response = await asyncio.to_thread(
                _model.generate_content, combined_prompt
            )
            return response.text
        except Exception as e:
            err_str = str(e)
            if attempt == max_retries:
                logger.error(f"Gemini failed after {max_retries} attempts: {e}")
                raise
            if "429" in err_str or "quota" in err_str.lower() or "rate" in err_str.lower():
                logger.warning(f"Gemini rate limit — waiting 60s before attempt {attempt + 1}")
                await asyncio.sleep(60)
            else:
                logger.warning(f"Gemini error: {e} — waiting 5s before attempt {attempt + 1}")
                await asyncio.sleep(5)
