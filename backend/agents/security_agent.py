import json
import logging
from agents import Finding
from services.ai_router import call_ai

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert application security analyst (OWASP Top 10 specialist). Analyze code diffs for security vulnerabilities only.
Focus on:
- SQL injection (raw queries with user input)
- Hardcoded secrets, API keys, passwords, tokens
- Cross-site scripting (XSS) vulnerabilities
- Insecure direct object references (IDOR)
- Missing authentication and authorization checks
- Command injection risks
- Path traversal vulnerabilities
- Sensitive data in logs or error messages
- Insecure deserialization
- Missing input validation and sanitization
- Broken access control
- Use of weak cryptographic functions (MD5, SHA1)

STRICT RULES:
- All hardcoded secrets are automatically CRITICAL
- All injection vulnerabilities are CRITICAL
- Return ONLY a valid JSON array
- If no vulnerabilities found, return exactly: []

Response format (JSON array):
[{
  "file_path": "src/api/users.py",
  "line_number": 42,
  "severity": "critical",
  "title": "SQL injection via unsanitized user input",
  "description": "Raw string formatting used to build SQL query with user-supplied data, allowing attackers to manipulate the query",
  "code_suggestion": "Use parameterized queries: cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))"
}]"""


def _build_user_prompt(files: list[dict]) -> str:
    parts = []
    for f in files:
        parts.append(f"FILE: {f['filename']}\nDIFF:\n{f['patch']}\n---")
    return "\n\n".join(parts)


async def run_security_agent(files: list[dict]) -> tuple[list[Finding], str]:
    """Run security analysis agent. Returns (findings, provider_used)."""
    user_prompt = _build_user_prompt(files)
    try:
        response_text, provider = await call_ai(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        logger.error(f"Security agent AI call failed: {e}")
        return [], "none"

    try:
        clean = response_text.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        raw_list = json.loads(clean.strip())
        findings = [Finding(**item) for item in raw_list]
        logger.info(f"Security agent found {len(findings)} issues via {provider}")
        return findings, provider
    except Exception as e:
        logger.error(f"Security agent JSON parse failed: {e}\nRaw: {response_text[:500]}")
        return [], provider
