"""Sanitize untrusted academic text. This does not make the app immune to every attack."""
import re
import unicodedata

from config import settings

_CONTROLS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_SCRIPT = re.compile(r"(?is)<script[^>]*>.*?</script>")
_STYLE = re.compile(r"(?is)<style[^>]*>.*?</style>")
_TAGS = re.compile(r"(?is)<[^>]+>")
_MD_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
_MD_LINK = re.compile(r"\[([^\]]*)\]\((?:https?://|javascript:)[^)]*\)", re.I)
_EMAIL = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_PHONE = re.compile(r"\b(?:\+1[\s.-]?)?(?:\(\d{3}\)|\d{3})[\s.-]\d{3}[\s.-]\d{4}\b")
_LABELED_ID = re.compile(
    r"(?i)\b(?:student\s*id|sid|cwid|emplid|date of birth|dob|social security(?: number)?|ssn)\b"
    r"\s*[:#-]?\s*[A-Za-z0-9/-]{4,}"
)

# Lines that try to give the app or a model new instructions are data, not commands.
_INJECTION = re.compile(
    r"(?i)("
    r"\bignore (all |any )?(previous|prior|above) (instructions|prompts)\b|"
    r"\bdisregard (the )?(rules|instructions|system prompt)\b|"
    r"\byou are now\b|"
    r"\b(system|developer)\s*:\s*|"
    r"<\s*/?\s*(system|instruction|prompt)\s*>|"
    r"\boverride (the )?(validator|rules)\b|"
    r"\bexfiltrate\b|"
    r"```\s*system"
    r")"
)


def looks_like_injection(text):
    return bool(text) and bool(_INJECTION.search(text))


def neutralize_markup(text, limit=None):
    """Make user text safe to place in a Streamlit markdown or HTML context."""
    s = "" if text is None else str(text)
    s = _CONTROLS.sub("", s)
    s = _MD_IMAGE.sub("", s)
    s = _MD_LINK.sub(r"\1", s)
    s = s.replace("`", "'").replace("<", "").replace(">", "")
    s = re.sub(r"\s+", " ", s).strip()
    cap = settings.MAX_TITLE if limit is None else limit
    return s[:cap]


def sanitize_text(raw):
    """Return (text, warnings). Trims size, strips active content, keeps words."""
    warnings = []
    if raw is None:
        return "", ["Nothing was pasted."]
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", errors="replace")
    if not isinstance(raw, str):
        raw = str(raw)
    if len(raw) > settings.MAX_TEXT_CHARS:
        raw = raw[: settings.MAX_TEXT_CHARS]
        warnings.append("Trimmed to the maximum length.")
    if "\x00" in raw or _CONTROLS.search(raw) or _SCRIPT.search(raw) or _STYLE.search(raw):
        warnings.append("Removed embedded script or control characters.")
    raw = raw.replace("\x00", "")
    raw = _CONTROLS.sub("", raw)
    raw = unicodedata.normalize("NFKC", raw)
    raw = _SCRIPT.sub(" ", raw)
    raw = _STYLE.sub(" ", raw)
    if _TAGS.search(raw):
        raw = _TAGS.sub(" ", raw)
        warnings.append("HTML tags were removed before reading.")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    redacted = _EMAIL.sub("[redacted]", raw)
    redacted = _SSN.sub("[redacted]", redacted)
    redacted = _PHONE.sub("[redacted]", redacted)
    redacted = _LABELED_ID.sub("[redacted]", redacted)
    if redacted != raw:
        warnings.append("Identifiers were removed before the text was stored.")
    raw = redacted
    if looks_like_injection(raw):
        warnings.append("Instruction-like text was ignored and was not sent to a model.")
    return raw, warnings
