import uuid
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, require_roles
from app.core.exceptions import ForbiddenError, NotFoundError
from app.db.session import get_db
from app.models import (
    AcademicIntervention,
    Concept,
    CourseEnrollment,
    Faculty,
    FrictionAnalysis,
    Proctor,
    ProctorAssignment,
    Student,
    Subject,
    User,
)
from app.schemas.common import InterventionCreateRequest

router = APIRouter(tags=["Faculty, Proctor & Coordinator"])


@router.get("/faculty/dashboard")
async def faculty_dashboard(
    current: CurrentUser = Depends(require_roles("faculty", "proctor", "coordinator", "admin")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    fac = (await db.execute(select(Faculty).where(Faculty.user_id == current.id))).scalar_one_or_none()
    subjects = (
        await db.execute(select(Subject).where(Subject.faculty_id == fac.id) if fac else select(Subject))
    ).scalars().all()

    heatmap = (
        await db.execute(
            select(FrictionAnalysis, Concept, Subject)
            .join(Concept, FrictionAnalysis.concept_id == Concept.id)
            .join(Subject, FrictionAnalysis.subject_id == Subject.id)
            .order_by(FrictionAnalysis.friction_score.desc())
        )
    ).all()

    interventions = (await db.execute(select(AcademicIntervention).limit(10))).scalars().all()

    return {
        "faculty_name": current.full_name,
        "managed_courses": [
            {"id": str(s.id), "code": s.code, "title": s.title, "credits": s.credits, "level": s.level}
            for s in subjects
        ],
        "concept_heatmap": [
            {
                "subject_code": s.code,
                "concept": c.name,
                "friction_score": fa.friction_score,
                "error_rate_percent": round(fa.error_rate * 100, 1),
                "confidence_band": fa.confidence_band,
                "suggested_intervention": (fa.evidence_summary or {}).get("suggested_intervention"),
            }
            for fa, c, s in heatmap
        ],
        "recent_interventions": [
            {
                "id": str(i.id),
                "action_type": i.action_type,
                "notes": i.notes,
                "outcome_status": i.outcome_status,
            }
            for i in interventions
        ],
    }


@router.post("/faculty/interventions", status_code=201)
async def create_intervention(
    body: InterventionCreateRequest,
    current: CurrentUser = Depends(require_roles("faculty", "proctor")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    fac = (await db.execute(select(Faculty).where(Faculty.user_id == current.id))).scalar_one_or_none()
    if not fac:
        raise NotFoundError("Faculty profile")

    role_used = "proctor" if "proctor" in current.roles and body.student_id else "faculty"
    item = AcademicIntervention(
        student_id=uuid.UUID(body.student_id) if body.student_id else None,
        faculty_id=fac.id,
        concept_id=uuid.UUID(body.concept_id) if body.concept_id else None,
        actor_role=role_used,
        action_type=body.action_type,
        notes=body.notes,
        outcome_status="in_progress",
    )
    db.add(item)
    await db.flush()
    return {"id": str(item.id), "outcome_status": item.outcome_status}


@router.get("/proctor/mentees")
async def proctor_mentees(
    current: CurrentUser = Depends(require_roles("proctor")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    fac = (await db.execute(select(Faculty).where(Faculty.user_id == current.id))).scalar_one_or_none()
    if not fac:
        raise NotFoundError("Faculty profile")
    proctor = (await db.execute(select(Proctor).where(Proctor.faculty_id == fac.id))).scalar_one_or_none()
    if not proctor:
        raise NotFoundError("Proctor profile")

    rows = (
        await db.execute(
            select(ProctorAssignment, Student, User)
            .join(Student, ProctorAssignment.student_id == Student.id)
            .join(User, Student.user_id == User.id)
            .where(ProctorAssignment.proctor_id == proctor.id, ProctorAssignment.is_active.is_(True))
        )
    ).all()

    mentees = []
    for _pa, st, usr in rows:
        enr = (await db.execute(select(CourseEnrollment).where(CourseEnrollment.student_id == st.id))).scalars().all()
        mentees.append(
            {
                "student_id": str(st.id),
                "full_name": usr.full_name,
                "roll_number": st.roll_number,
                "current_semester": st.current_semester,
                "courses_count": len(enr),
                "needs_guidance": True,
            }
        )
    return {"proctor_name": current.full_name, "mentees": mentees}


@router.get("/proctor/mentees/{student_id}")
async def proctor_mentee_detail(
    student_id: str,
    current: CurrentUser = Depends(require_roles("proctor")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    sid = uuid.UUID(student_id)
    fac = (await db.execute(select(Faculty).where(Faculty.user_id == current.id))).scalar_one()
    proctor = (await db.execute(select(Proctor).where(Proctor.faculty_id == fac.id))).scalar_one()

    assigned = (
        await db.execute(
            select(ProctorAssignment).where(
                ProctorAssignment.proctor_id == proctor.id,
                ProctorAssignment.student_id == sid,
                ProctorAssignment.is_active.is_(True),
            )
        )
    ).scalar_one_or_none()
    if not assigned:
        raise ForbiddenError("Access restricted to assigned mentees only")

    st, usr = (
        await db.execute(select(Student, User).join(User, Student.user_id == User.id).where(Student.id == sid))
    ).one()
    interventions = (
        await db.execute(select(AcademicIntervention).where(AcademicIntervention.student_id == sid))
    ).scalars().all()

    return {
        "student_id": str(st.id),
        "full_name": usr.full_name,
        "roll_number": st.roll_number,
        "current_semester": st.current_semester,
        "interventions": [
            {"id": str(i.id), "action_type": i.action_type, "notes": i.notes, "status": i.outcome_status}
            for i in interventions
        ],
    }


@router.get("/coordinator/analytics")
async def coordinator_analytics(
    _current: CurrentUser = Depends(require_roles("coordinator", "admin")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    subjects = (await db.execute(select(Subject))).scalars().all()
    frictions = (
        await db.execute(
            select(FrictionAnalysis, Subject, Concept)
            .join(Subject, FrictionAnalysis.subject_id == Subject.id)
            .join(Concept, FrictionAnalysis.concept_id == Concept.id)
            .order_by(FrictionAnalysis.friction_score.desc())
        )
    ).all()
    interventions = (await db.execute(select(AcademicIntervention))).scalars().all()

    return {
        "department": "Computer Science & Engineering (AU-R24)",
        "total_courses_seeded": len(subjects),
        "total_interventions": len(interventions),
        "subject_friction_summary": [
            {
                "subject_code": s.code,
                "subject_title": s.title,
                "concept": c.name,
                "friction_score": fa.friction_score,
                "confidence_band": fa.confidence_band,
            }
            for fa, s, c in frictions
        ],
        "regulation_credit_target": 160,
    }
