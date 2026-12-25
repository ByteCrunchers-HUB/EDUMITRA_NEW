import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Feedback(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Anonymized feedback table: intentionally holds NO student_id or user_id."""

    __tablename__ = "feedback"

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    semester_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("semesters.id"), nullable=False)
    scrubbed_text: Mapped[str] = mapped_column(Text, nullable=False)
    topic_cluster: Mapped[Optional[str]] = mapped_column(String(120))
    sentiment_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)


class FeedbackSubmissionToken(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "feedback_submission_tokens"

    feedback_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False)
    hmac_dedupe_key: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    semester_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("semesters.id"), nullable=False)


class FeedbackConceptMapping(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "feedback_concept_mappings"

    feedback_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False)
    concept_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("concepts.id", ondelete="CASCADE"), nullable=False)
    similarity_score: Mapped[float] = mapped_column(Float, nullable=False)
    mapping_method: Mapped[str] = mapped_column(String(48), default="hybrid_cosine", nullable=False)


class FrictionAnalysis(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "friction_analysis"

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    semester_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("semesters.id"), nullable=False)
    concept_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("concepts.id", ondelete="CASCADE"), nullable=False)
    friction_score: Mapped[float] = mapped_column(Float, nullable=False)
    error_rate: Mapped[float] = mapped_column(Float, nullable=False)
    response_sample_size: Mapped[int] = mapped_column(Integer, nullable=False)
    feedback_mentions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    confidence_band: Mapped[str] = mapped_column(String(24), nullable=False)
    evidence_summary: Mapped[dict] = mapped_column(JSON, default=dict)
    data_source: Mapped[str] = mapped_column(String(32), default="official", nullable=False)


class LearningResource(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "learning_resources"

    concept_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("concepts.id", ondelete="CASCADE"), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(32), nullable=False)  # video, textbook, practice, notes
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    url: Mapped[Optional[str]] = mapped_column(String(500))
    isbn_or_ref: Mapped[Optional[str]] = mapped_column(String(120))
    approval_status: Mapped[str] = mapped_column(String(32), default="approved", nullable=False)
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("faculty.id"))


class Recommendation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "recommendations"

    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    concept_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("concepts.id", ondelete="CASCADE"), nullable=False)
    resource_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("learning_resources.id", ondelete="CASCADE"), nullable=False)
    friction_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("friction_analysis.id"))
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)


class AcademicIntervention(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "academic_interventions"

    student_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"))
    faculty_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("faculty.id"), nullable=False)
    concept_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("concepts.id"))
    actor_role: Mapped[str] = mapped_column(String(24), nullable=False)  # faculty, proctor
    action_type: Mapped[str] = mapped_column(String(48), nullable=False)
    notes: Mapped[str] = mapped_column(Text, nullable=False)
    outcome_status: Mapped[str] = mapped_column(String(32), default="planned", nullable=False)
    follow_up_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class Notification(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "notifications"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    channel: Mapped[str] = mapped_column(String(24), default="in_app", nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class AnalysisJob(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "analysis_jobs"

    institution_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("institutions.id"), nullable=False)
    triggered_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    job_type: Mapped[str] = mapped_column(String(48), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="completed", nullable=False)
    progress: Mapped[dict] = mapped_column(JSON, default=dict)
    error_detail: Mapped[Optional[dict]] = mapped_column(JSON)


class AuditLog(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "audit_logs"

    institution_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("institutions.id"), nullable=False)
    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_id: Mapped[Optional[uuid.UUID]] = mapped_column()
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
