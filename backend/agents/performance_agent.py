import json
import logging
from agents import Finding
from services.ai_router import call_ai

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert performance engineer. Analyze code diffs for performance problems only.
Focus on:
- N+1 database query problems in loops
- Missing database indexes (inferred from ORM queries)
- Synchronous blocking calls inside async functions
- Inefficient algorithms (O(n²) when O(n) possible)
- Large data fetched when only subset needed
- Missing pagination on list endpoints
- Unnecessary repeated computation in loops
- Missing caching for expensive operations
- Unnecessary re-renders in React components
- Large bundle imports when only part is needed
- Memory leaks from event listeners not removed
- Missing database connection pooling

STRICT RULES:
- Only flag real performance problems, not micro optimizations
- Return ONLY a valid JSON array
- If no issues found, return exactly: []

Response format (JSON array):
[{
  "file_path": "src/api/posts.py",
  "line_number": 87,
  "severity": "warning",
  "title": "N+1 query inside loop fetching user for each post",
  "description": "User lookup is performed individually for every post in the list, causing N+1 database queries. With 100 posts this makes 101 queries instead of 2.",
  "code_suggestion": "Use select_related or prefetch_related to load users in a single query: Post.objects.select_related('author').all()"
}]"""


def _build_user_prompt(files: list[dict]) -> str:
    parts = []
    for f in files:
        parts.append(f"FILE: {f['filename']}\nDIFF:\n{f['patch']}\n---")
    return "\n\n".join(parts)


async def run_performance_agent(files: list[dict]) -> tuple[list[Finding], str]:
    """Run performance analysis agent. Returns (findings, provider_used)."""
    user_prompt = _build_user_prompt(files)
    try:
        response_text, provider = await call_ai(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        logger.error(f"Performance agent AI call failed: {e}")
        return [], "none"

    try:
        clean = response_text.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        raw_list = json.loads(clean.strip())
        findings = [Finding(**item) for item in raw_list]
        logger.info(f"Performance agent found {len(findings)} issues via {provider}")
        return findings, provider
    except Exception as e:
        logger.error(f"Performance agent JSON parse failed: {e}\nRaw: {response_text[:500]}")
        return [], provider
