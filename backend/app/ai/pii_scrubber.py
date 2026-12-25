import re

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b")
_ROLL_RE = re.compile(r"\b\d{2}[A-Za-z]\d{2}[A-Za-z]\d{2,4}[A-Za-z0-9]{0,2}\b")
_ID_MENTION_RE = re.compile(r"\b(?:my\s+name\s+is|i\s+am|roll\s*(?:no|number)?\s*(?:is|:)?)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?", re.IGNORECASE)


def scrub_pii(text: str) -> str:
    """Strip common student PII before storing or analyzing anonymous feedback."""
    cleaned = _EMAIL_RE.sub("[EMAIL]", text)
    cleaned = _PHONE_RE.sub("[PHONE]", cleaned)
    cleaned = _ROLL_RE.sub("[ROLL_NO]", cleaned)
    cleaned = _ID_MENTION_RE.sub("[REDACTED_IDENTITY]", cleaned)
    return " ".join(cleaned.split())
