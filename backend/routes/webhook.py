import asyncio
import logging
from fastapi import APIRouter, Request, HTTPException, BackgroundTasks, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Review
from services.github_service import verify_webhook_signature, get_pr_details, get_pr_files
from agents.orchestrator import run_full_review

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/webhook")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Receive GitHub webhook events.
    Only acts on pull_request events with action: opened / synchronize / reopened.
    """
    # ── 1. Verify signature ───────────────────────────────────────────────────
    payload_body = await request.body()
    signature    = request.headers.get("X-Hub-Signature-256", "")

    if not verify_webhook_signature(payload_body, signature):
        logger.warning("Webhook signature verification failed")
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    # ── 2. Parse event ────────────────────────────────────────────────────────
    event_type = request.headers.get("X-GitHub-Event", "")
    logger.info(f"GitHub Event Type: {event_type}")
    if event_type != "pull_request":
        return {"status": "ignored", "reason": f"event type '{event_type}' not handled"}

    payload = await request.json()
    action  = payload.get("action", "")
    logger.info(f"GitHub PR Action: {action}")

    if action not in ("opened", "synchronize", "reopened"):
        logger.warning(f"Ignored action: {action}")
        return {"status": "ignored", "reason": f"action '{action}' not handled"}

    # ── 3. Extract PR identifiers ─────────────────────────────────────────────
    pr       = payload["pull_request"]
    pr_number = pr["number"]
    repo      = payload["repository"]
    owner     = repo["owner"]["login"]
    repo_name = repo["name"]

    logger.info(f"Processing PR #{pr_number} on {owner}/{repo_name} (action: {action})")

    # ── 4. Fetch PR details & files from GitHub ───────────────────────────────
    try:
        pr_details = await get_pr_details(owner, repo_name, pr_number)
        files      = await get_pr_files(owner, repo_name, pr_number)
    except Exception as e:
        logger.error(f"Failed to fetch PR data: {e}")
        raise HTTPException(status_code=502, detail="Failed to fetch PR data from GitHub")

    if not files:
        return {"status": "skipped", "reason": "No reviewable files changed"}

    # ── 5. Create Review record ────────────────────────────────────────────────
    review = Review(
        pr_number   = pr_number,
        repo_name   = repo_name,
        repo_owner  = owner,
        pr_title    = pr_details["title"],
        pr_author   = pr_details["author"],
        pr_url      = pr_details["html_url"],
        commit_sha  = pr_details["commit_sha"],
        status      = "pending",
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    # ── 6. Kick off full review in the background ─────────────────────────────
    pr_data = {
        "repo_owner": owner,
        "repo_name":  repo_name,
        "pr_number":  pr_number,
        "commit_sha": pr_details["commit_sha"],
    }

    background_tasks.add_task(
        run_full_review, review.id, pr_data, files, db
    )

    logger.info(f"Review {review.id} queued for PR #{pr_number}")
    return {
        "status":    "queued",
        "review_id": review.id,
        "pr_number": pr_number,
        "files":     len(files),
    }
