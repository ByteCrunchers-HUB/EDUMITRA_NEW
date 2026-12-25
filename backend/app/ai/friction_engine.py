import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Sequence

_STOPWORDS = {
    "i", "am", "is", "are", "the", "a", "an", "with", "in", "on", "of", "to", "for",
    "and", "or", "but", "not", "understand", "struggle", "struggling", "difficult",
    "hard", "confusing", "confused", "need", "help", "topic", "concept", "very", "much",
}
_CONTRAST_SPLIT_RE = re.compile(r"\b(?:but|however|although|yet|except)\b", re.IGNORECASE)
_STRUGGLE_CUES = (
    "struggle", "struggling", "difficult", "hard", "confusing", "confused",
    "cannot", "can't", "dont understand", "don't understand", "weak", "stuck", "tough", "issue",
)
_POSITIVE_CUES = ("understand", "clear", "easy", "good at", "comfortable", "got")


@dataclass
class ConceptCandidate:
    id: str
    name: str
    keywords: list[str]


@dataclass
class ConceptMatch:
    concept_id: str
    concept_name: str
    similarity: float
    sentiment: float  # negative = struggle, positive = understood


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if t not in _STOPWORDS and len(t) > 1]


def _cosine(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    dot = sum(a[k] * b[k] for k in common)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def _clause_sentiment(clause: str) -> float:
    low = clause.lower()
    neg = sum(1 for cue in _STRUGGLE_CUES if cue in low)
    pos = sum(1 for cue in _POSITIVE_CUES if cue in low)
    if neg > pos:
        return -0.8
    if pos > neg:
        return 0.6
    return -0.2


def map_feedback_to_concepts(
    scrubbed_text: str,
    concepts: Sequence[ConceptCandidate],
    min_similarity: float = 0.25,
) -> list[ConceptMatch]:
    """Map contrastive clauses like 'I understand X, but struggle with Y' to syllabus concepts."""
    clauses = [c.strip() for c in _CONTRAST_SPLIT_RE.split(scrubbed_text) if c.strip()]
    if not clauses:
        clauses = [scrubbed_text]

    best_by_concept: dict[str, ConceptMatch] = {}
    for clause in clauses:
        c_tokens = Counter(_tokenize(clause))
        sentiment = _clause_sentiment(clause)
        clause_lower = clause.lower()
        for concept in concepts:
            doc_tokens = Counter(_tokenize(concept.name + " " + " ".join(concept.keywords)))
            sim = _cosine(c_tokens, doc_tokens)
            if concept.name.lower() in clause_lower:
                sim = max(sim, 0.92)
            if sim >= min_similarity:
                prev = best_by_concept.get(concept.id)
                if prev is None or sentiment < prev.sentiment or (sentiment == prev.sentiment and sim > prev.similarity):
                    best_by_concept[concept.id] = ConceptMatch(
                        concept_id=concept.id,
                        concept_name=concept.name,
                        similarity=round(sim, 3),
                        sentiment=sentiment,
                    )

    return sorted(best_by_concept.values(), key=lambda m: (m.sentiment, -m.similarity))


def compute_friction_score(
    error_rate: float,
    repeat_error_rate: float,
    feedback_mentions: int,
    sample_size: int,
    prereq_gap: float = 0.0,
) -> tuple[float, str]:
    """Transparent weighted friction formula with sample-size confidence gating."""
    if sample_size < 3 and feedback_mentions < 2:
        return 0.0, "insufficient_data"

    fb_signal = min(1.0, feedback_mentions / 8.0)
    raw = (
        0.45 * min(1.0, error_rate)
        + 0.25 * min(1.0, repeat_error_rate)
        + 0.20 * fb_signal
        + 0.10 * min(1.0, prereq_gap)
    )
    score = round(raw * 100.0, 1)
    if sample_size >= 10 or (sample_size >= 5 and feedback_mentions >= 3):
        band = "high"
    elif sample_size >= 5 or feedback_mentions >= 2:
        band = "medium"
    else:
        band = "low"
    return score, band
