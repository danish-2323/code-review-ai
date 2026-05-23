import json
import logging
from agents import Finding
from services.ai_router import call_ai

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert code bug detector. Analyze the provided code diffs and identify real bugs only.
Focus on:
- Null/undefined pointer dereferences
- Off-by-one errors in loops and array access
- Unhandled exceptions and missing error handling
- Race conditions in async/concurrent code
- Incorrect boolean logic and wrong conditions
- Missing return statements causing None returns
- Variable shadowing causing wrong values
- Infinite loop risks
- Type mismatches and unsafe type casting
- Resource leaks (unclosed files, connections)

STRICT RULES:
- Only report actual bugs, not style issues
- Only flag lines that exist in the diff (added lines)
- Return ONLY a valid JSON array of findings
- If no bugs found, return exactly: []
- Never include explanation text outside the JSON

Response format (JSON array):
[{
  "file_path": "src/api/users.py",
  "line_number": 42,
  "severity": "critical",
  "title": "Null pointer dereference on user object",
  "description": "user.get_profile() is called without checking if user is None, will crash when user not found in database",
  "code_suggestion": "if user is None:\\n    raise HTTPException(404)\\nprofile = user.get_profile()"
}]"""


def _build_user_prompt(files: list[dict]) -> str:
    parts = []
    for f in files:
        parts.append(f"FILE: {f['filename']}\nDIFF:\n{f['patch']}\n---")
    return "\n\n".join(parts)


async def run_bug_agent(files: list[dict]) -> tuple[list[Finding], str]:
    """Run bug detection agent. Returns (findings, provider_used)."""
    user_prompt = _build_user_prompt(files)
    try:
        response_text, provider = await call_ai(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        logger.error(f"Bug agent AI call failed: {e}")
        return [], "none"

    try:
        # Strip markdown code fences if present
        clean = response_text.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        raw_list = json.loads(clean.strip())
        findings = [Finding(**item) for item in raw_list]
        logger.info(f"Bug agent found {len(findings)} issues via {provider}")
        return findings, provider
    except Exception as e:
        logger.error(f"Bug agent JSON parse failed: {e}\nRaw: {response_text[:500]}")
        return [], provider
