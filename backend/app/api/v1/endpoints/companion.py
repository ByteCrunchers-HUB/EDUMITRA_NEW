import uuid
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.rag_pipeline import RetrievedChunk, generate_grounded_reply, retrieve_relevant_chunks
from app.api.deps import CurrentUser, get_current_user
from app.core.exceptions import NotFoundError
from app.db.session import get_db
from app.models import RagChunk, Subject
from app.schemas.common import CompanionAskRequest

router = APIRouter(prefix="/companion", tags=["AI Learning Companion"])


@router.post("/ask")
async def ask_companion(
    body: CompanionAskRequest,
    _current: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    sid = uuid.UUID(body.subject_id)
    subj = (await db.execute(select(Subject).where(Subject.id == sid))).scalar_one_or_none()
    if not subj:
        raise NotFoundError("Course")

    chunks_orm = (
        await db.execute(
            select(RagChunk).where(RagChunk.subject_id == sid, RagChunk.source_status == "approved")
        )
    ).scalars().all()

    candidates = [
        RetrievedChunk(
            source_label=c.source_label,
            content=c.content,
            page_number=c.page_number,
            subject_code=subj.code,
        )
        for c in chunks_orm
    ]
    retrieved = retrieve_relevant_chunks(body.query, candidates, top_k=3)
    result = await generate_grounded_reply(
        query=body.query,
        mode=body.mode,
        subject_title=subj.title,
        subject_code=subj.code,
        retrieved=retrieved,
    )
    return result
