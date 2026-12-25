import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class CourseCategory(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "course_categories"

    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)


class AssessmentScheme(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessment_schemes"

    regulation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("regulations.id"), nullable=False)
    course_type: Mapped[str] = mapped_column(String(64), nullable=False)  # THEORY_50_50, WORKSHOP_100_0, etc.
    cie_max: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    see_max: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    formula_config: Mapped[dict] = mapped_column(JSON, default=dict)


class Subject(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "subjects"
    __table_args__ = (UniqueConstraint("regulation_id", "code", name="uq_subject_reg_code"),)

    department_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("departments.id"), nullable=False)
    regulation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("regulations.id"), nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("course_categories.id"), nullable=False)
    assessment_scheme_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessment_schemes.id"), nullable=False)
    faculty_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("faculty.id"))

    code: Mapped[str] = mapped_column(String(24), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    level: Mapped[str] = mapped_column(String(8), default="FC", nullable=False)  # FC, IC, AC
    recommended_semester: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    l_hours: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    t_hours: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    p_hours: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    credits: Mapped[float] = mapped_column(Float, default=3.0, nullable=False)
    syllabus_status: Mapped[str] = mapped_column(String(32), default="approved", nullable=False)
    textbooks: Mapped[list] = mapped_column(JSON, default=list)
    reference_books: Mapped[list] = mapped_column(JSON, default=list)
    e_learning_links: Mapped[list] = mapped_column(JSON, default=list)

    category = relationship("CourseCategory")
    assessment_scheme = relationship("AssessmentScheme")


class CourseEnrollment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "course_enrollments"
    __table_args__ = (UniqueConstraint("student_id", "subject_id", "semester_id", name="uq_student_subj_sem"),)

    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    semester_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("semesters.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="enrolled", nullable=False)  # enrolled, passed, failed
    grade_letter: Mapped[Optional[str]] = mapped_column(String(8))
    grade_points: Mapped[Optional[float]] = mapped_column(Float)


class Prerequisite(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "prerequisites"
    __table_args__ = (UniqueConstraint("subject_id", "required_subject_id", name="uq_prereq_pair"),)

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    required_subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    relation_type: Mapped[str] = mapped_column(String(24), default="mandatory", nullable=False)


class CourseOutcome(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "course_outcomes"

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    code: Mapped[str] = mapped_column(String(16), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    bloom_level: Mapped[str] = mapped_column(String(32), default="Apply", nullable=False)


class ProgramOutcome(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "program_outcomes"

    program_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("programs.id", ondelete="CASCADE"), nullable=False)
    code: Mapped[str] = mapped_column(String(16), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class CoPoMapping(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "co_po_mappings"
    __table_args__ = (UniqueConstraint("course_outcome_id", "program_outcome_id", name="uq_co_po"),)

    course_outcome_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("course_outcomes.id", ondelete="CASCADE"), nullable=False)
    program_outcome_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("program_outcomes.id", ondelete="CASCADE"), nullable=False)
    weight: Mapped[int] = mapped_column(Integer, nullable=False)


class SyllabusDocument(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "syllabus_documents"

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    uploaded_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    extracted_preview: Mapped[dict] = mapped_column(JSON, default=dict)
    parse_status: Mapped[str] = mapped_column(String(32), default="ai_draft", nullable=False)
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"))
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class SyllabusUnit(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "syllabus_units"

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    unit_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    practice_notes: Mapped[Optional[str]] = mapped_column(Text)
    approval_status: Mapped[str] = mapped_column(String(32), default="approved", nullable=False)


class Topic(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "topics"

    unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("syllabus_units.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class Concept(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "concepts"

    topic_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    difficulty_band: Mapped[str] = mapped_column(String(24), default="intermediate", nullable=False)
    prerequisite_concept_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("concepts.id"))
    keywords: Mapped[list] = mapped_column(JSON, default=list)


class RagChunk(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "rag_chunks"

    subject_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    concept_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("concepts.id"))
    document_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("syllabus_documents.id"))
    page_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    source_label: Mapped[str] = mapped_column(String(255), nullable=False)
    source_status: Mapped[str] = mapped_column(String(32), default="approved", nullable=False)
