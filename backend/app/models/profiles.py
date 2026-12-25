import uuid
from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Student(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "students"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    program_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("programs.id"), nullable=False)
    regulation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("regulations.id"), nullable=False)
    roll_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    batch_year: Mapped[int] = mapped_column(Integer, nullable=False)
    current_semester: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    user = relationship("User")
    program = relationship("Program")
    regulation = relationship("Regulation")


class Faculty(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "faculty"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    department_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("departments.id"), nullable=False)
    employee_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    designation: Mapped[str] = mapped_column(String(80), default="Assistant Professor", nullable=False)

    user = relationship("User")
    department = relationship("Department")


class Proctor(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "proctors"

    faculty_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("faculty.id", ondelete="CASCADE"), unique=True, nullable=False)
    max_mentees: Mapped[int] = mapped_column(Integer, default=20, nullable=False)

    faculty = relationship("Faculty")


class ProctorAssignment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "proctor_assignments"
    __table_args__ = (
        UniqueConstraint("proctor_id", "student_id", "academic_year_id", name="uq_proctor_student_ay"),
    )

    proctor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("proctors.id", ondelete="CASCADE"), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("academic_years.id"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
