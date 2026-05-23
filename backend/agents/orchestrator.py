import asyncio
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from agents import Finding
from agents.bug_agent import run_bug_agent
from agents.security_agent import run_security_agent
from agents.performance_agent import run_performance_agent
from services.github_service import post_review_with_comments, post_pr_comment
from models import Review, ReviewComment

logger = logging.getLogger(__name__)

SEVERITY_ORDER = {"critical": 0, "warning": 1, "suggestion": 2}
SEVERITY_EMOJI = {"critical": "🔴", "warning": "🟡", "suggestion": "🔵"}


def _deduplicate(findings: list[Finding]) -> list[Finding]:
    """Keep only the highest-severity finding per (file_path, line_number)."""
    best: dict[tuple, Finding] = {}
    for f in findings:
        key = (f.file_path, f.line_number)
        if key not in best or SEVERITY_ORDER[f.severity] < SEVERITY_ORDER[best[key].severity]:
            best[key] = f
    return list(best.values())


def _sort_findings(findings: list[Finding]) -> list[Finding]:
    return sorted(findings, key=lambda f: SEVERITY_ORDER[f.severity])


def _build_summary(findings: list[Finding], provider: str) -> str:
    critical  = [f for f in findings if f.severity == "critical"]
    warnings  = [f for f in findings if f.severity == "warning"]
    suggstns  = [f for f in findings if f.severity == "suggestion"]

    lines = [
        "## AI Code Review Summary\n",
        f"🔴 **{len(critical)} Critical Issues**",
        f"🟡 **{len(warnings)} Warnings**",
        f"🔵 **{len(suggstns)} Suggestions**",
    ]

    if critical:
        lines.append("\n### Critical Issues:")
        for f in critical:
            lines.append(f"- **{f.title}** (`{f.file_path}`)")

    if warnings:
        lines.append("\n### Warnings:")
        for f in warnings:
            lines.append(f"- **{f.title}** (`{f.file_path}`)")

    lines.append(f"\n*Review powered by {provider.capitalize()} AI*")
    return "\n".join(lines)


async def run_full_review(review_id: int, pr_data: dict, files_data: list[dict], db: Session):
    """
    Orchestrate the full review pipeline:
    1. Run 3 agents in parallel
    2. Merge, deduplicate, sort findings
    3. Save to DB
    4. Post to GitHub
    5. Update review record
    """
    start_time = datetime.utcnow()

    # ── 1. Mark as processing ────────────────────────────────────────────────
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        logger.error(f"Review {review_id} not found in DB")
        return
    review.status = "processing"
    db.commit()

    try:
        # ── 2. Run all 3 agents simultaneously ───────────────────────────────
        results = await asyncio.gather(
            run_bug_agent(files_data),
            run_security_agent(files_data),
            run_performance_agent(files_data),
            return_exceptions=True,
        )

        # ── 3. Collect findings, tolerate individual agent failures ──────────
        agent_types = ["bug", "security", "performance"]
        all_findings: list[tuple[Finding, str]] = []  # (finding, agent_type)
        provider_used = "gemini"

        for agent_type, result in zip(agent_types, results):
            if isinstance(result, Exception):
                logger.error(f"{agent_type} agent raised exception: {result}")
                continue
            findings, provider = result
            if provider and provider != "none":
                provider_used = provider
            for f in findings:
                all_findings.append((f, agent_type))

        # ── 4. Deduplicate & sort ─────────────────────────────────────────────
        # Deduplicate per agent type separately to preserve agent attribution
        deduped_by_agent: dict[str, list[Finding]] = {t: [] for t in agent_types}
        for finding, agent_type in all_findings:
            deduped_by_agent[agent_type].append(finding)

        # Global dedup across all agents
        all_flat = [f for f, _ in all_findings]
        deduped_flat = _deduplicate(all_flat)
        deduped_set = {(f.file_path, f.line_number, f.title) for f in deduped_flat}

        sorted_findings_with_agent = [
            (f, t) for f, t in all_findings
            if (f.file_path, f.line_number, f.title) in deduped_set
        ]
        sorted_findings_with_agent.sort(key=lambda x: SEVERITY_ORDER[x[0].severity])

        # ── 5. Save comments to DB ────────────────────────────────────────────
        for finding, agent_type in sorted_findings_with_agent:
            comment = ReviewComment(
                review_id=review_id,
                file_path=finding.file_path,
                line_number=finding.line_number,
                agent_type=agent_type,
                severity=finding.severity,
                title=finding.title,
                description=finding.description,
                code_suggestion=finding.code_suggestion,
            )
            db.add(comment)
        db.commit()

        # ── 6. Count by severity ──────────────────────────────────────────────
        all_deduped = [f for f, _ in sorted_findings_with_agent]
        critical_count  = sum(1 for f in all_deduped if f.severity == "critical")
        warning_count   = sum(1 for f in all_deduped if f.severity == "warning")
        suggestion_count = sum(1 for f in all_deduped if f.severity == "suggestion")
        total_issues    = len(all_deduped)

        # ── 7. Build summary & post to GitHub ────────────────────────────────
        summary = _build_summary(all_deduped, provider_used)

        github_comments = [
            {
                "file_path":       f.file_path,
                "line_number":     f.line_number,
                "severity":        f.severity,
                "title":           f.title,
                "description":     f.description,
                "code_suggestion": f.code_suggestion,
            }
            for f in all_deduped
        ]

        owner      = pr_data["repo_owner"]
        repo       = pr_data["repo_name"]
        pr_number  = pr_data["pr_number"]
        commit_sha = pr_data["commit_sha"]

        await post_review_with_comments(
            owner, repo, pr_number, commit_sha, github_comments, summary
        )
        await post_pr_comment(owner, repo, pr_number, summary)

        # ── 8. Update review record ───────────────────────────────────────────
        elapsed = (datetime.utcnow() - start_time).total_seconds()
        review.status                = "completed"
        review.total_issues          = total_issues
        review.critical_count        = critical_count
        review.warning_count         = warning_count
        review.suggestion_count      = suggestion_count
        review.ai_provider_used      = provider_used
        review.processing_time_seconds = elapsed
        review.completed_at          = datetime.utcnow()
        db.commit()

        logger.info(
            f"Review {review_id} completed in {elapsed:.1f}s — "
            f"{total_issues} issues ({critical_count} critical, "
            f"{warning_count} warnings, {suggestion_count} suggestions)"
        )

        return {
            "review_id":        review_id,
            "total_issues":     total_issues,
            "critical_count":   critical_count,
            "warning_count":    warning_count,
            "suggestion_count": suggestion_count,
            "provider_used":    provider_used,
            "elapsed_seconds":  elapsed,
        }

    except Exception as e:
        logger.error(f"Review {review_id} failed: {e}", exc_info=True)
        review.status = "failed"
        db.commit()
        raise
