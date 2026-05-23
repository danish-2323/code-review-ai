import logging
from datetime import datetime, timedelta
from collections import Counter
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import (
    Review, ReviewComment,
    ReviewSchema, ReviewDetailSchema,
    PaginatedReviewsSchema, StatsSchema,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


# ── GET /api/reviews ──────────────────────────────────────────────────────────

@router.get("/reviews", response_model=PaginatedReviewsSchema)
def list_reviews(
    page:     int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status:   str | None = Query(None),
    db: Session = Depends(get_db),
):
    """Return paginated list of reviews, newest first."""
    q = db.query(Review)
    if status:
        q = q.filter(Review.status == status)
    total   = q.count()
    reviews = (
        q.order_by(Review.created_at.desc())
         .offset((page - 1) * per_page)
         .limit(per_page)
         .all()
    )
    pages = max(1, (total + per_page - 1) // per_page)
    return PaginatedReviewsSchema(
        reviews=[ReviewSchema.model_validate(r) for r in reviews],
        total=total,
        page=page,
        pages=pages,
    )


# ── GET /api/reviews/{review_id} ──────────────────────────────────────────────

@router.get("/reviews/{review_id}", response_model=ReviewDetailSchema)
def get_review(review_id: int, db: Session = Depends(get_db)):
    """Return a single review with all its comments."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return ReviewDetailSchema.model_validate(review)


# ── GET /api/stats ────────────────────────────────────────────────────────────

@router.get("/stats", response_model=StatsSchema)
def get_stats(db: Session = Depends(get_db)):
    """Return aggregate statistics for the dashboard."""
    total_reviews     = db.query(Review).count()
    completed_reviews = db.query(Review).filter(Review.status == "completed").count()

    totals = db.query(
        func.coalesce(func.sum(Review.total_issues),     0),
        func.coalesce(func.sum(Review.critical_count),   0),
        func.coalesce(func.sum(Review.warning_count),    0),
        func.coalesce(func.sum(Review.suggestion_count), 0),
    ).one()
    total_issues, critical_issues, warning_issues, suggestion_issues = totals

    avg_issues_per_pr = (
        round(total_issues / completed_reviews, 2) if completed_reviews else 0.0
    )

    cutoff = datetime.utcnow() - timedelta(days=7)
    reviews_last_7_days = (
        db.query(Review).filter(Review.created_at >= cutoff).count()
    )

    # Most common severity across all comments
    severity_counts = (
        db.query(ReviewComment.severity, func.count(ReviewComment.id))
          .group_by(ReviewComment.severity)
          .all()
    )
    if severity_counts:
        most_common_severity = max(severity_counts, key=lambda x: x[1])[0]
    else:
        most_common_severity = "none"

    # AI provider breakdown
    provider_rows = (
        db.query(Review.ai_provider_used, func.count(Review.id))
          .filter(Review.ai_provider_used.isnot(None))
          .group_by(Review.ai_provider_used)
          .all()
    )
    ai_provider_breakdown = {row[0]: row[1] for row in provider_rows}

    return StatsSchema(
        total_reviews=total_reviews,
        completed_reviews=completed_reviews,
        total_issues=total_issues,
        critical_issues=critical_issues,
        warning_issues=warning_issues,
        suggestion_issues=suggestion_issues,
        avg_issues_per_pr=avg_issues_per_pr,
        reviews_last_7_days=reviews_last_7_days,
        most_common_severity=most_common_severity,
        ai_provider_breakdown=ai_provider_breakdown,
    )
