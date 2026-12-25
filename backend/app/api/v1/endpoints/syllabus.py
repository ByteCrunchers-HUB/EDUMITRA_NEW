import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, get_current_user, require_roles
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models import (
    AssessmentScheme,
    Concept,
    CourseCategory,
    CourseOutcome,
    Prerequisite,
    Subject,
    SyllabusUnit,
    Topic,
)
from app.schemas.common import SyllabusDraftCreateRequest

router = APIRouter(prefix="/syllabus", tags=["Smart Syllabus Explorer"])


@router.get("/courses")
async def list_courses(
    semester: int | None = Query(default=None),
    category: str | None = Query(default=None),
    _current: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    stmt = (
        select(Subject, CourseCategory, AssessmentScheme)
        .join(CourseCategory, Subject.category_id == CourseCategory.id)
        .join(AssessmentScheme, Subject.assessment_scheme_id == AssessmentScheme.id)
    )
    if semester is not None:
        stmt = stmt.where(Subject.recommended_semester == semester)
    if category:
        stmt = stmt.where(CourseCategory.code == category.upper())

    rows = (await db.execute(stmt.order_by(Subject.recommended_semester, Subject.code))).all()
    return {
        "courses": [
            {
                "id": str(s.id),
                "code": s.code,
                "title": s.title,
                "level": s.level,
                "category": c.code,
                "category_name": c.name,
                "semester": s.recommended_semester,
                "ltpc": f"{s.l_hours}-{s.t_hours}-{s.p_hours}-{int(s.credits)}",
                "credits": s.credits,
                "cie_max": sch.cie_max,
                "see_max": sch.see_max,
                "syllabus_status": s.syllabus_status,
            }
            for s, c, sch in rows
        ]
    }


@router.get("/courses/{subject_id}")
async def get_course_detail(
    subject_id: str,
    _current: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    sid = uuid.UUID(subject_id)
    row = (
        await db.execute(
            select(Subject, CourseCategory, AssessmentScheme)
            .join(CourseCategory, Subject.category_id == CourseCategory.id)
            .join(AssessmentScheme, Subject.assessment_scheme_id == AssessmentScheme.id)
            .where(Subject.id == sid)
        )
    ).first()
    if not row:
        raise NotFoundError("Course")
    subj, cat, sch = row

    prereq_rows = (
        await db.execute(
            select(Subject)
            .join(Prerequisite, Prerequisite.required_subject_id == Subject.id)
            .where(Prerequisite.subject_id == sid)
        )
    ).scalars().all()

    cos = (await db.execute(select(CourseOutcome).where(CourseOutcome.subject_id == sid).order_by(CourseOutcome.code))).scalars().all()
    units = (
        await db.execute(
            select(SyllabusUnit).where(SyllabusUnit.subject_id == sid).order_by(SyllabusUnit.unit_number)
        )
    ).scalars().all()

    unit_tree = []
    for u in units:
        topics = (await db.execute(select(Topic).where(Topic.unit_id == u.id).order_by(Topic.sort_order))).scalars().all()
        topic_list = []
        for t in topics:
            concepts = (await db.execute(select(Concept).where(Concept.topic_id == t.id))).scalars().all()
            topic_list.append(
                {
                    "id": str(t.id),
                    "title": t.title,
                    "concepts": [
                        {
                            "id": str(c.id),
                            "name": c.name,
                            "description": c.description,
                            "difficulty_band": c.difficulty_band,
                        }
                        for c in concepts
                    ],
                }
            )
        unit_tree.append(
            {
                "id": str(u.id),
                "unit_number": u.unit_number,
                "title": u.title,
                "practice_notes": u.practice_notes,
                "approval_status": u.approval_status,
                "topics": topic_list,
            }
        )

    return {
        "id": str(subj.id),
        "code": subj.code,
        "title": subj.title,
        "level": subj.level,
        "category": f"{cat.code} - {cat.name}",
        "semester": subj.recommended_semester,
        "ltpc": f"{subj.l_hours}-{subj.t_hours}-{subj.p_hours}-{int(subj.credits)}",
        "credits": subj.credits,
        "assessment": {"cie_max": sch.cie_max, "see_max": sch.see_max, "type": sch.course_type},
        "prerequisites": [{"id": str(p.id), "code": p.code, "title": p.title} for p in prereq_rows],
        "course_outcomes": [{"code": co.code, "description": co.description, "bloom": co.bloom_level} for co in cos],
        "units": unit_tree,
        "textbooks": subj.textbooks,
        "reference_books": subj.reference_books,
        "e_learning_links": subj.e_learning_links,
    }


@router.post("/courses/{subject_id}/units", status_code=201)
async def add_syllabus_unit_draft(
    subject_id: str,
    body: SyllabusDraftCreateRequest,
    _current: CurrentUser = Depends(require_roles("faculty", "coordinator", "admin")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    sid = uuid.UUID(subject_id)
    subj = (await db.execute(select(Subject).where(Subject.id == sid))).scalar_one_or_none()
    if not subj:
        raise NotFoundError("Course")

    status_val = "approved" if body.approve_immediately else "ai_draft"
    unit = SyllabusUnit(
        subject_id=sid,
        unit_number=body.unit_number,
        title=body.title,
        practice_notes=body.practice_notes,
        approval_status=status_val,
    )
    db.add(unit)
    await db.flush()

    for idx, t_title in enumerate(body.topics, start=1):
        t = Topic(unit_id=unit.id, title=t_title, sort_order=idx)
        db.add(t)
        await db.flush()
        db.add(Concept(topic_id=t.id, name=t_title, keywords=t_title.lower().split()))

    return {"unit_id": str(unit.id), "approval_status": status_val, "title": unit.title}
