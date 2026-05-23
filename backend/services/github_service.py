import hmac
import hashlib
import logging
import httpx
from config import settings

logger = logging.getLogger(__name__)

BASE_URL = "https://api.github.com"
HEADERS = {
    "Authorization": f"Bearer {settings.GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

SKIP_EXTENSIONS = {
    ".md", ".txt", ".json", ".yaml", ".yml", ".lock",
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico",
    ".pdf", ".csv",
}

SEVERITY_EMOJI = {
    "critical": "🔴",
    "warning":  "🟡",
    "suggestion": "🔵",
}


def verify_webhook_signature(payload_body: bytes, signature_header: str) -> bool:
    """Verify GitHub webhook HMAC-SHA256 signature."""
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    expected_sig = "sha256=" + hmac.new(
        settings.GITHUB_WEBHOOK_SECRET.encode("utf-8"),
        payload_body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected_sig, signature_header)


async def get_pr_details(owner: str, repo: str, pr_number: int) -> dict:
    """Fetch PR metadata from GitHub."""
    url = f"{BASE_URL}/repos/{owner}/{repo}/pulls/{pr_number}"
    async with httpx.AsyncClient(headers=HEADERS, timeout=30) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()
    return {
        "title":       data["title"],
        "author":      data["user"]["login"],
        "base_branch": data["base"]["ref"],
        "head_branch": data["head"]["ref"],
        "body":        data.get("body") or "",
        "html_url":    data["html_url"],
        "commit_sha":  data["head"]["sha"],
        "created_at":  data["created_at"],
    }


async def get_pr_files(owner: str, repo: str, pr_number: int) -> list[dict]:
    """Fetch changed files for a PR, filtered and truncated."""
    url = f"{BASE_URL}/repos/{owner}/{repo}/pulls/{pr_number}/files"
    async with httpx.AsyncClient(headers=HEADERS, timeout=30) as client:
        resp = await client.get(url, params={"per_page": 100})
        resp.raise_for_status()
        files = resp.json()

    result = []
    for f in files:
        filename: str = f.get("filename", "")
        status: str   = f.get("status", "")
        patch: str    = f.get("patch") or ""

        # Skip removed files
        if status == "removed":
            continue

        # Skip non-code file types
        ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext in SKIP_EXTENSIONS:
            continue

        # Skip files with no diff
        if not patch.strip():
            continue

        result.append({
            "filename":  filename,
            "status":    status,
            "additions": f.get("additions", 0),
            "deletions": f.get("deletions", 0),
            "patch":     patch[:3000],   # hard cap per file
        })

    return result


def _format_comment_body(severity: str, title: str, description: str,
                          code_suggestion: str | None) -> str:
    emoji = SEVERITY_EMOJI.get(severity, "🔵")
    label = severity.upper()
    body = f"{emoji} **[{label}] {title}**\n\n{description}"
    if code_suggestion:
        body += f"\n\n💡 **Suggestion:**\n```\n{code_suggestion}\n```"
    return body


async def post_review_with_comments(
    owner: str,
    repo: str,
    pr_number: int,
    commit_sha: str,
    comments: list[dict],
    summary_body: str,
) -> dict:
    """
    Post a PR review with inline comments via GitHub Reviews API.
    Comments without a valid line_number are dropped here and posted
    separately as PR-level comments by the caller.
    """
    inline = []
    pr_level = []

    for c in comments:
        body = _format_comment_body(
            c["severity"], c["title"], c["description"], c.get("code_suggestion")
        )
        if c.get("line_number"):
            inline.append({
                "path": c["file_path"],
                "line": c["line_number"],
                "body": body,
            })
        else:
            pr_level.append(body)

    url = f"{BASE_URL}/repos/{owner}/{repo}/pulls/{pr_number}/reviews"
    payload = {
        "commit_id": commit_sha,
        "body":      summary_body,
        "event":     "COMMENT",
        "comments":  inline,
    }

    async with httpx.AsyncClient(headers=HEADERS, timeout=30) as client:
        resp = await client.post(url, json=payload)
        if resp.status_code not in (200, 201):
            logger.error(f"GitHub review post failed {resp.status_code}: {resp.text}")
        resp.raise_for_status()
        result = resp.json()

    # Post PR-level comments for findings without a line number
    for body in pr_level:
        await post_pr_comment(owner, repo, pr_number, body)

    return result


async def post_pr_comment(owner: str, repo: str, pr_number: int, body: str) -> dict:
    """Post a plain comment on the PR (issues endpoint)."""
    url = f"{BASE_URL}/repos/{owner}/{repo}/issues/{pr_number}/comments"
    async with httpx.AsyncClient(headers=HEADERS, timeout=30) as client:
        resp = await client.post(url, json={"body": body})
        if resp.status_code not in (200, 201):
            logger.error(f"GitHub PR comment failed {resp.status_code}: {resp.text}")
        resp.raise_for_status()
        return resp.json()
