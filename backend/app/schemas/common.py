from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8)
    role: str = Field(pattern="^(student|faculty)$")
    roll_or_emp_code: str = Field(min_length=3, max_length=32)


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class FeedbackCreateRequest(BaseModel):
    subject_id: str
    text: str = Field(min_length=5, max_length=1500)


class CompanionAskRequest(BaseModel):
    subject_id: str
    query: str = Field(min_length=2, max_length=1000)
    mode: str = Field(default="explain", pattern="^(explain|step_by_step|practice|prerequisites)$")


class InterventionCreateRequest(BaseModel):
    student_id: Optional[str] = None
    concept_id: Optional[str] = None
    action_type: str = Field(default="guided_revision_plan")
    notes: str = Field(min_length=5, max_length=1000)


class SyllabusDraftCreateRequest(BaseModel):
    unit_number: int = Field(ge=1, le=8)
    title: str = Field(min_length=3, max_length=200)
    practice_notes: Optional[str] = None
    topics: list[str] = Field(default_factory=list)
    approve_immediately: bool = False
