import uuid
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.friction_engine import ConceptCandidate, compute_friction_score, map_feedback_to_concepts
from app.ai.pii_scrubber import scrub_pii
from app.api.deps import CurrentUser, get_current_user, require_roles
from app.core.exceptions import NotFoundError
from app.core.security import feedback_dedupe_hmac
from app.db.session import get_db
from app.models import (
    Concept,
    Feedback,
    FeedbackConceptMapping,
    FeedbackSubmissionToken,
    FrictionAnalysis,
    Semester,
    Student,
    Subject,
    SyllabusUnit,
    Topic,
)
from app.schemas.common import FeedbackCreateRequest

router = APIRouter(prefix="/friction", tags=["Academic Friction Detector"])


@router.post("/feedback", status_code=201)
async def submit_anonymous_feedback(
    body: FeedbackCreateRequest,
    current: CurrentUser = Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    sid = uuid.UUID(body.subject_id)
    subj = (await db.execute(select(Subject).where(Subject.id == sid))).scalar_one_or_none()
    if not subj:
        raise NotFoundError("Course")

    student = (await db.execute(select(Student).where(Student.user_id == current.id))).scalar_one()
    sem = (await db.execute(select(Semester).where(Semester.number == student.current_semester))).scalar_one()

    scrubbed = scrub_pii(body.text)

    # Fetch concepts for this subject
    concept_rows = (
        await db.execute(
            select(Concept)
            .join(Topic, Concept.topic_id == Topic.id)
            .join(SyllabusUnit, Topic.unit_id == SyllabusUnit.id)
            .where(SyllabusUnit.subject_id == sid)
        )
    ).scalars().all()

    candidates = [ConceptCandidate(id=str(c.id), name=c.name, keywords=c.keywords or []) for c in concept_rows]
    matches = map_feedback_to_concepts(scrubbed, candidates)

    avg_sent = round(sum(m.sentiment for m in matches) / len(matches), 2) if matches else -0.3
    fb = Feedback(
        subject_id=sid,
        semester_id=sem.id,
        scrubbed_text=scrubbed,
        topic_cluster=matches[0].concept_name if matches else "General Course Difficulty",
        sentiment_score=avg_sent,
    )
    db.add(fb)
    await db.flush()

    # Store only salted HMAC for dedupe/rate limiting — zero student_id on Feedback
    db.add(
        FeedbackSubmissionToken(
            feedback_id=fb.id,
            hmac_dedupe_key=feedback_dedupe_hmac(str(student.id), str(sid), str(sem.id)),
            semester_id=sem.id,
        )
    )

    mapped_out = []
    for m in matches:
        cid = uuid.UUID(m.concept_id)
        db.add(FeedbackConceptMapping(feedback_id=fb.id, concept_id=cid, similarity_score=m.similarity))
        mapped_out.append({"concept": m.concept_name, "similarity": m.similarity, "sentiment": m.sentiment})

        # Update friction analysis if struggling
        if m.sentiment < 0:
            fa = (
                await db.execute(
                    select(FrictionAnalysis).where(
                        FrictionAnalysis.subject_id == sid,
                        FrictionAnalysis.concept_id == cid,
                    )
                )
            ).scalar_one_or_none()
            if fa:
                fa.feedback_mentions += 1
                new_score, new_band = compute_friction_score(
                    fa.error_rate, 0.5, fa.feedback_mentions, fa.response_sample_size
                )
                fa.friction_score = new_score
                fa.confidence_band = new_band
            else:
                new_score, new_band = compute_friction_score(0.0, 0.0, 1, 1)
                db.add(
                    FrictionAnalysis(
                        subject_id=sid,
                        semester_id=sem.id,
                        concept_id=cid,
                        friction_score=new_score,
                        error_rate=0.0,
                        response_sample_size=1,
                        feedback_mentions=1,
                        confidence_band=new_band,
                        evidence_summary={"anonymized_themes": ["Reported in student feedback"]},
                    )
                )

    return {
        "feedback_id": str(fb.id),
        "anonymized": True,
        "scrubbed_preview": scrubbed,
        "mapped_concepts": mapped_out,
    }


@router.get("/courses/{subject_id}")
async def get_course_friction(
    subject_id: str,
    _current: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    sid = uuid.UUID(subject_id)
    subj = (await db.execute(select(Subject).where(Subject.id == sid))).scalar_one_or_none()
    if not subj:
        raise NotFoundError("Course")

    rows = (
        await db.execute(
            select(FrictionAnalysis, Concept)
            .join(Concept, FrictionAnalysis.concept_id == Concept.id)
            .where(FrictionAnalysis.subject_id == sid)
            .order_by(FrictionAnalysis.friction_score.desc())
        )
    ).all()

    fb_count = len((await db.execute(select(Feedback).where(Feedback.subject_id == sid))).scalars().all())

    return {
        "subject": {"id": str(subj.id), "code": subj.code, "title": subj.title},
        "total_anonymous_feedback": fb_count,
        "k_anonymity_met": fb_count >= 5,
        "concepts": [
            {
                "concept_id": str(c.id),
                "concept_name": c.name,
                "friction_score": fa.friction_score,
                "error_rate_percent": round(fa.error_rate * 100, 1),
                "sample_size": fa.response_sample_size,
                "feedback_mentions": fa.feedback_mentions,
                "confidence_band": fa.confidence_band,
                "evidence": fa.evidence_summary if fb_count >= 5 else {"note": "Themes hidden until k>=5 submissions"},
            }
            for fa, c in rows
        ],
    }
