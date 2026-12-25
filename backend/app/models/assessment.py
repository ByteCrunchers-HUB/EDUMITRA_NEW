import uuid
from datetime import date
from typing import Optional

from sqlalchemy import Boolean, Date, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Assessment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessments"

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    semester_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("semesters.id"), nullable=False)
    assessment_type: Mapped[str] = mapped_column(String(24), nullable=False)  # IE1, IE2, LA, DDA, LAB, SEE
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    max_marks: Mapped[float] = mapped_column(Float, nullable=False)
    conducted_on: Mapped[Optional[date]] = mapped_column(Date)
    data_source: Mapped[str] = mapped_column(String(32), default="official", nullable=False)


class AssessmentComponent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessment_components"

    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False)
    scheme_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessment_schemes.id"), nullable=False)
    component_code: Mapped[str] = mapped_column(String(24), nullable=False)
    weight_percent: Mapped[float] = mapped_column(Float, nullable=False)
    max_marks: Mapped[float] = mapped_column(Float, nullable=False)
    aggregation_rule: Mapped[str] = mapped_column(String(32), default="sum", nullable=False)


class Question(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "questions"

    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False)
    course_outcome_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("course_outcomes.id"))
    question_no: Mapped[str] = mapped_column(String(24), nullable=False)
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)
    max_marks: Mapped[float] = mapped_column(Float, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(24), default="medium", nullable=False)


class QuestionConcept(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "question_concepts"
    __table_args__ = (UniqueConstraint("question_id", "concept_id", name="uq_question_concept"),)

    question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    concept_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("concepts.id", ondelete="CASCADE"), nullable=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)


class StudentResponse(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_responses"
    __table_args__ = (UniqueConstraint("student_id", "question_id", name="uq_student_question"),)

    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    marks_obtained: Mapped[float] = mapped_column(Float, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    error_tag: Mapped[Optional[str]] = mapped_column(String(64))
    data_source: Mapped[str] = mapped_column(String(32), default="official", nullable=False)
