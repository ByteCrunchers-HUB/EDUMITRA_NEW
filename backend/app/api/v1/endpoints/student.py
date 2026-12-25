from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CurrentUser, require_roles
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models import (
    Assessment,
    AssessmentScheme,
    Concept,
    CourseCategory,
    CourseEnrollment,
    FrictionAnalysis,
    LearningResource,
    Program,
    Question,
    QuestionConcept,
    Recommendation,
    Regulation,
    Student,
    StudentResponse,
    Subject,
)

router = APIRouter(prefix="/student", tags=["Student"])


@router.get("/dashboard")
async def student_dashboard(
    current: CurrentUser = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    student = (await db.execute(select(Student).where(Student.user_id == current.id))).scalar_one_or_none()
    if not student:
        raise NotFoundError("Student profile")

    program = (await db.execute(select(Program).where(Program.id == student.program_id))).scalar_one()
    reg = (await db.execute(select(Regulation).where(Regulation.id == student.regulation_id))).scalar_one()

    enrollments = (
        await db.execute(
            select(CourseEnrollment, Subject, CourseCategory)
            .join(Subject, CourseEnrollment.subject_id == Subject.id)
            .join(CourseCategory, Subject.category_id == CourseCategory.id)
            .where(CourseEnrollment.student_id == student.id)
        )
    ).all()

    earned_credits = sum(subj.credits for enr, subj, _ in enrollments if enr.status == "passed")
    active_credits = sum(subj.credits for enr, subj, _ in enrollments if enr.status == "enrolled")
    passed_with_gp = [(subj.credits, enr.grade_points) for enr, subj, _ in enrollments if enr.status == "passed" and enr.grade_points is not None]
    cgpa = round(sum(c * gp for c, gp in passed_with_gp) / sum(c for c, _ in passed_with_gp), 2) if passed_with_gp else 0.0

    active_subjects = [
        {
            "subject_id": str(subj.id),
            "code": subj.code,
            "title": subj.title,
            "credits": subj.credits,
            "level": subj.level,
            "category": cat.code,
        }
        for enr, subj, cat in enrollments
        if enr.status == "enrolled"
    ]

    recs_rows = (
        await db.execute(
            select(Recommendation, Concept, LearningResource)
            .join(Concept, Recommendation.concept_id == Concept.id)
            .join(LearningResource, Recommendation.resource_id == LearningResource.id)
            .where(Recommendation.student_id == student.id, Recommendation.status == "active")
            .limit(5)
        )
    ).all()
    recommendations = [
        {
            "id": str(rec.id),
            "concept_name": concept.name,
            "resource_title": res.title,
            "resource_type": res.resource_type,
            "url": res.url or res.isbn_or_ref,
            "rationale": rec.rationale,
        }
        for rec, concept, res in recs_rows
    ]

    assessments = (await db.execute(select(Assessment).limit(4))).scalars().all()
    upcoming = [
        {
            "id": str(a.id),
            "title": a.title,
            "type": a.assessment_type,
            "max_marks": a.max_marks,
            "date": a.conducted_on.isoformat() if a.conducted_on else None,
        }
        for a in assessments
    ]

    return {
        "profile": {
            "full_name": current.full_name,
            "roll_number": student.roll_number,
            "department": "Computer Science & Engineering",
            "program": program.name,
            "regulation": reg.code,
            "batch_year": student.batch_year,
            "current_semester": student.current_semester,
        },
        "credits": {
            "earned": earned_credits,
            "active": active_credits,
            "required": program.total_credits_required,
            "completion_percent": round((earned_credits / program.total_credits_required) * 100, 1),
        },
        "cgpa": cgpa,
        "enrolled_subjects": active_subjects,
        "upcoming_assessments": upcoming,
        "recommendations": recommendations,
    }


@router.get("/performance")
async def student_performance(
    current: CurrentUser = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    student = (await db.execute(select(Student).where(Student.user_id == current.id))).scalar_one_or_none()
    if not student:
        raise NotFoundError("Student profile")

    responses = (
        await db.execute(
            select(StudentResponse, Question, Assessment, Subject)
            .join(Question, StudentResponse.question_id == Question.id)
            .join(Assessment, Question.assessment_id == Assessment.id)
            .join(Subject, Assessment.subject_id == Subject.id)
            .where(StudentResponse.student_id == student.id)
        )
    ).all()

    by_type: dict[str, dict] = {}
    concept_gaps: list[dict] = []
    for resp, q, assess, subj in responses:
        bucket = by_type.setdefault(
            assess.assessment_type,
            {"type": assess.assessment_type, "obtained": 0.0, "max": 0.0, "subject": subj.code},
        )
        bucket["obtained"] += resp.marks_obtained
        bucket["max"] += q.max_marks

        if not resp.is_correct:
            q_concepts = (
                await db.execute(
                    select(Concept).join(QuestionConcept, QuestionConcept.concept_id == Concept.id).where(QuestionConcept.question_id == q.id)
                )
            ).scalars().all()
            for c in q_concepts:
                concept_gaps.append(
                    {
                        "concept": c.name,
                        "assessment": assess.assessment_type,
                        "score": f"{resp.marks_obtained}/{q.max_marks}",
                        "error_tag": resp.error_tag,
                    }
                )

    enrollments = (
        await db.execute(
            select(CourseEnrollment, Subject, AssessmentScheme)
            .join(Subject, CourseEnrollment.subject_id == Subject.id)
            .join(AssessmentScheme, Subject.assessment_scheme_id == AssessmentScheme.id)
            .where(CourseEnrollment.student_id == student.id)
        )
    ).all()

    course_history = [
        {
            "code": s.code,
            "title": s.title,
            "credits": s.credits,
            "status": e.status,
            "grade": e.grade_letter or "In Progress",
            "scheme": f"CIE {sch.cie_max} / SEE {sch.see_max}",
        }
        for e, s, sch in enrollments
    ]

    return {
        "assessment_breakdown": list(by_type.values()),
        "concept_gaps": concept_gaps,
        "course_history": course_history,
        "regulation_note": "IE1/IE2/LA/DDA internal split configurable pending 28-page Regulations PDF verification.",
    }


@router.get("/recommendations")
async def student_recommendations(
    current: CurrentUser = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    student = (await db.execute(select(Student).where(Student.user_id == current.id))).scalar_one_or_none()
    if not student:
        raise NotFoundError("Student profile")

    rows = (
        await db.execute(
            select(Recommendation, Concept, LearningResource, FrictionAnalysis)
            .join(Concept, Recommendation.concept_id == Concept.id)
            .join(LearningResource, Recommendation.resource_id == LearningResource.id)
            .outerjoin(FrictionAnalysis, Recommendation.friction_id == FrictionAnalysis.id)
            .where(Recommendation.student_id == student.id)
        )
    ).all()

    return {
        "items": [
            {
                "id": str(rec.id),
                "concept": c.name,
                "title": res.title,
                "resource_type": res.resource_type,
                "url": res.url,
                "isbn_or_ref": res.isbn_or_ref,
                "rationale": rec.rationale,
                "friction_score": fr.friction_score if fr else None,
                "status": rec.status,
            }
            for rec, c, res, fr in rows
        ]
    }
