import re
from dataclasses import dataclass
from typing import Sequence

import httpx

from app.core.config import get_settings


@dataclass
class RetrievedChunk:
    source_label: str
    content: str
    page_number: int
    subject_code: str


def retrieve_relevant_chunks(
    query: str,
    chunks: Sequence[RetrievedChunk],
    top_k: int = 4,
) -> list[RetrievedChunk]:
    q_words = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored: list[tuple[float, RetrievedChunk]] = []
    for ch in chunks:
        c_words = set(re.findall(r"[a-z0-9]+", (ch.content + " " + ch.source_label).lower()))
        overlap = len(q_words & c_words)
        if overlap > 0:
            scored.append((overlap / max(1, len(q_words) ** 0.5), ch))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:top_k]] if scored else list(chunks[: min(2, len(chunks))])


async def generate_grounded_reply(
    query: str,
    mode: str,
    subject_title: str,
    subject_code: str,
    retrieved: Sequence[RetrievedChunk],
) -> dict:
    settings = get_settings()
    citations = [
        {"label": c.source_label, "page": c.page_number, "subject_code": c.subject_code}
        for c in retrieved
    ]
    context_block = "\n\n".join(f"[{c.source_label} (p.{c.page_number})]: {c.content}" for c in retrieved)

    system_prompt = (
        "You are EduMitra, an academic learning companion for Aditya University B.Tech students. "
        "Answer ONLY using the provided approved syllabus context. Never invent university regulations, "
        "credit rules, or grading policies. Cite sources inline as [Source Label]. "
        f"Requested mode: {mode}. Course: {subject_code} - {subject_title}."
    )

    if settings.GEMINI_API_KEY:
        gemini_models = ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")
        last_err = ""
        headers = {"Content-Type": "application/json", "x-goog-api-key": settings.GEMINI_API_KEY}
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": f"{system_prompt}\n\nApproved Context:\n{context_block}\n\nStudent Question: {query}"
                        }
                    ]
                }
            ]
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            for model_name in gemini_models:
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
                    resp = await client.post(url, headers=headers, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        text = data["candidates"][0]["content"]["parts"][0]["text"]
                        return {
                            "answer": text,
                            "citations": citations,
                            "provider": f"gemini ({model_name})",
                            "llm_active": True,
                        }
                    last_err = f"{model_name}: HTTP {resp.status_code} {resp.text[:160]}"
                except Exception as exc:
                    last_err = f"{model_name}: {exc}"
    else:
        last_err = "GEMINI_API_KEY not configured"

    if settings.OPENAI_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                    json={
                        "model": "gpt-4o-mini",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {
                                "role": "user",
                                "content": f"Approved Context:\n{context_block}\n\nStudent Question: {query}",
                            },
                        ],
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    text = data["choices"][0]["message"]["content"]
                    return {"answer": text, "citations": citations, "provider": "openai"}
        except Exception:
            pass

    # Deterministic, syllabus-grounded synthesis fallback (always works in offline/hackathon demos)
    answer = _build_grounded_fallback(query, mode, subject_code, subject_title, retrieved)
    return {
        "answer": answer,
        "citations": citations,
        "provider": "syllabus_rag_local",
        "llm_active": False,
        "fallback_reason": last_err,
    }


def _build_grounded_fallback(
    query: str,
    mode: str,
    subject_code: str,
    subject_title: str,
    retrieved: Sequence[RetrievedChunk],
) -> str:
    low = query.lower()
    if any(k in low for k in ("attendance", "detention", "condonation", "sgpa", "cgpa", "grace mark")):
        return (
            "I cannot confirm official attendance, condonation, or SGPA/CGPA grading thresholds because "
            "the 28-page Aditya University B.Tech Regulations 2024 PDF has not been uploaded yet. "
            "I only cite verified official documents—please check with your Academic Coordinator or upload the Regulations PDF."
        )

    if not retrieved:
        return (
            f"No approved syllabus chunks matched your question in {subject_code} ({subject_title}). "
            "Try asking about a specific unit, topic, or concept from the syllabus."
        )

    primary = retrieved[0]
    if mode == "practice":
        return (
            f"### Practice Check — {subject_code} ({subject_title})\n"
            f"Grounded in **[{primary.source_label}]**:\n\n"
            f"1. **Concept Recall:** Explain the core mechanism behind *{primary.source_label}* in your own words.\n"
            f"2. **Step-by-Step Trace:** Trace an example by hand using the syllabus scope: _{primary.content[:220]}..._\n"
            f"3. **Edge Case:** What happens on boundary inputs (empty structure, single node, or degenerate matrix)?\n\n"
            f"_Citation: {primary.source_label} (Curriculum p.{primary.page_number})_"
        )

    if mode == "step_by_step" or "inorder" in low or "traversal" in low:
        return (
            f"### Step-by-Step Guide — {subject_code} ({subject_title})\n"
            f"Based on **[{primary.source_label}]**:\n\n"
            f"{primary.content}\n\n"
            "**Mental Model (Left → Root → Right):**\n"
            "1. Keep descending left until a node has no left child.\n"
            "2. Visit/record the current node.\n"
            "3. Move to its right child and repeat.\n\n"
            "_Tip: Trace the call stack on a 5-node tree before coding iteratively with an explicit stack._"
        )

    snippets = "\n".join(f"- **[{c.source_label}]**: {c.content}" for c in retrieved[:3])
    return (
        f"### Syllabus-Grounded Answer ({subject_code} — {subject_title})\n"
        f"{snippets}\n\n"
        "_All points above are retrieved directly from approved syllabus units._"
    )
