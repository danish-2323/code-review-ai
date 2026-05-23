from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from database import Base


# ─── SQLAlchemy ORM Models ────────────────────────────────────────────────────

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pr_number = Column(Integer, nullable=False)
    repo_name = Column(String(255), nullable=False)
    repo_owner = Column(String(255), nullable=False)
    pr_title = Column(String(500), nullable=False)
    pr_author = Column(String(255), nullable=False)
    pr_url = Column(String(500), nullable=False)
    commit_sha = Column(String(100), nullable=False)
    status = Column(String(50), default="pending")
    total_issues = Column(Integer, default=0)
    critical_count = Column(Integer, default=0)
    warning_count = Column(Integer, default=0)
    suggestion_count = Column(Integer, default=0)
    ai_provider_used = Column(String(50), nullable=True)
    processing_time_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    comments = relationship(
        "ReviewComment", back_populates="review", cascade="all, delete-orphan"
    )


class ReviewComment(Base):
    __tablename__ = "review_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False)
    file_path = Column(String(500), nullable=False)
    line_number = Column(Integer, nullable=True)
    agent_type = Column(String(50), nullable=False)   # bug / security / performance
    severity = Column(String(50), nullable=False)     # critical / warning / suggestion
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    code_suggestion = Column(Text, nullable=True)
    github_comment_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    review = relationship("Review", back_populates="comments")


# ─── Pydantic Schemas ─────────────────────────────────────────────────────────

class ReviewCommentSchema(BaseModel):
    id: int
    review_id: int
    file_path: str
    line_number: Optional[int] = None
    agent_type: str
    severity: str
    title: str
    description: str
    code_suggestion: Optional[str] = None
    github_comment_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ReviewSchema(BaseModel):
    id: int
    pr_number: int
    repo_name: str
    repo_owner: str
    pr_title: str
    pr_author: str
    pr_url: str
    commit_sha: str
    status: str
    total_issues: int
    critical_count: int
    warning_count: int
    suggestion_count: int
    ai_provider_used: Optional[str] = None
    processing_time_seconds: Optional[float] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ReviewDetailSchema(ReviewSchema):
    comments: List[ReviewCommentSchema] = []

    class Config:
        from_attributes = True


class PaginatedReviewsSchema(BaseModel):
    reviews: List[ReviewSchema]
    total: int
    page: int
    pages: int


class StatsSchema(BaseModel):
    total_reviews: int
    completed_reviews: int
    total_issues: int
    critical_issues: int
    warning_issues: int
    suggestion_issues: int
    avg_issues_per_pr: float
    reviews_last_7_days: int
    most_common_severity: str
    ai_provider_breakdown: dict
