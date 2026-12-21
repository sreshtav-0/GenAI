"""Accept a date or weight only when the quote itself contains it."""
import re
import uuid
from datetime import date, timedelta

from config import settings
from src.sanitize import looks_like_injection, neutralize_markup

MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sept": 9, "sep": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
}
_MN = "|".join(sorted(MONTHS, key=len, reverse=True))
ISO_RE = re.compile(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)")
SLASH_RE = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?:/(\d{4}|\d{2}))?(?![\d/])")
MONTH_FIRST_RE = re.compile(
    rf"\b({_MN})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s*(\d{{4}}))?\b", re.I)
DAY_FIRST_RE = re.compile(
    rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_MN})\b\.?(?:,?\s*(\d{{4}}))?", re.I)
TERM_RE = re.compile(r"\b(fall|spring|summer|winter)\b\D{{0,24}}?(\d{{4}})", re.I)
NUM_RE = re.compile(r"\d+(?:\.\d+)?")
KIND_PATTERNS = (
    ("quiz", r"\bquiz(?:zes)?\b"),
    ("project", r"\bproject\b"),
    ("assignment", r"\b(?:assignment|homework|problem set|essay|lab)\b"),
    ("exam", r"\b(?:exam|midterm|final)\b"),
)


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def quote_ok(quote, source_text):
    return bool(quote) and norm(quote) in norm(source_text)


def derive_kind(quote, hinted=None):
    if hinted in settings.KINDS and hinted != "other":
        if re.search(dict(KIND_PATTERNS).get(hinted, r"a^"), str(quote), re.I):
            return hinted
    q = str(quote).lower()
    for kind, pat in KIND_PATTERNS:
        if re.search(pat, q):
            return kind
    return hinted if hinted in settings.KINDS else "other"


COMPACT_RE = re.compile(r"(?<!\d)(\d{4})(\d{2})(\d{2})(?!\d)")


def quote_dates(quote):
    out = []
    for m in ISO_RE.finditer(quote):
        out.append((int(m[1]), int(m[2]), int(m[3])))
    for m in COMPACT_RE.finditer(quote):
        month, day = int(m[2]), int(m[3])
        if 1 <= month <= 12 and 1 <= day <= 31:
            out.append((int(m[1]), month, day))
    for m in SLASH_RE.finditer(quote):
        year = m[3]
        month, day = int(m[1]), int(m[2])
        if month > 12 and day <= 12:
            month, day = day, month
        y = None if year is None else (int(year) if len(year) == 4 else 2000 + int(year))
        out.append((y, month, day))
    for m in MONTH_FIRST_RE.finditer(quote):
        out.append((int(m[3]) if m[3] else None, MONTHS[m[1].lower()], int(m[2])))
    for m in DAY_FIRST_RE.finditer(quote):
        out.append((int(m[3]) if m[3] else None, MONTHS[m[2].lower()], int(m[1])))
    return out


def header_info(source_text):
    lines = [line for line in source_text.splitlines() if line.strip()][:8]
    for line in lines:
        m = TERM_RE.search(line)
        if m:
            return f"{m[1].title()} {m[2]}", int(m[2])
    return None, None


def inferred_year(month, day, today):
    """Nearest upcoming calendar date. The UI must show this origin."""
    try:
        this_year = date(today.year, month, day)
    except ValueError:
        return None
    if this_year >= today - timedelta(days=14):
        return today.year
    try:
        date(today.year + 1, month, day)
    except ValueError:
        return None
    return today.year + 1


def check_date(candidate, quote, header_year, today):
    try:
        found = date.fromisoformat(str(candidate))
    except (TypeError, ValueError):
        return None, "missing", "missing"
    if not (1 <= found.month <= 12 and 1 <= found.day <= 31):
        return None, "missing", "missing"
    for year, month, day in quote_dates(quote):
        if month != found.month or day != found.day:
            continue
        if year is not None:
            if year == found.year:
                return found.isoformat(), "extracted", "item"
            continue
        if header_year is not None and header_year == found.year:
            return found.isoformat(), "header", "header"
        if header_year is None and inferred_year(month, day, today) == found.year:
            return found.isoformat(), "inferred", "inferred_upcoming"
    return None, "missing", "missing"


def _blank_dates(quote):
    text = ISO_RE.sub(" ", quote)
    text = SLASH_RE.sub(" ", text)
    text = MONTH_FIRST_RE.sub(" ", text)
    text = DAY_FIRST_RE.sub(" ", text)
    text = COMPACT_RE.sub(" ", text)
    return re.sub(r"\b(?:19|20)\d{2}\b", " ", text)


def check_weight(candidate, quote):
    if isinstance(candidate, bool) or candidate is None or candidate == "":
        return None
    try:
        weight = float(str(candidate).strip().rstrip("%"))
    except (TypeError, ValueError):
        return None
    if weight != weight or not 0 <= weight <= 100:
        return None
    return weight if any(abs(float(n) - weight) < 1e-6 for n in NUM_RE.findall(_blank_dates(quote))) else None


def check_score(candidate, quote):
    """A score counts only when the quote names it as a score, grade, or earned mark."""
    if not re.search(r"\b(score|grade|earned)\b", str(quote), re.I):
        return None
    if isinstance(candidate, bool) or candidate is None or candidate == "":
        return None
    try:
        score = float(str(candidate).strip().rstrip("%"))
    except (TypeError, ValueError):
        return None
    if score != score or not 0 <= score <= 100:
        return None
    return score if any(abs(float(n) - score) < 1e-6 for n in NUM_RE.findall(quote)) else None


def validate(candidates, source_text, today):
    label, header_year = header_info(source_text)
    items = []
    for candidate in candidates or []:
        if not isinstance(candidate, dict) or len(items) >= settings.MAX_ITEMS:
            continue
        quote = str(candidate.get("source_quote") or "").strip()[: settings.MAX_LINE]
        title = neutralize_markup(candidate.get("title") or "", settings.MAX_TITLE)
        if not title or not quote_ok(quote, source_text):
            continue
        if looks_like_injection(quote) or looks_like_injection(title):
            continue
        due, date_origin, year_origin = check_date(
            candidate.get("due_date"), quote, header_year, today)
        weight = check_weight(candidate.get("weight_percent"), quote)
        score = None
        score_origin = "missing"
        if candidate.get("score_explicit") is True:
            score = check_score(candidate.get("score_percent"), quote)
            if score is not None:
                score_origin = "gradebook"
        items.append({
            "item_id": uuid.uuid4().hex[:8],
            "title": title,
            "kind": derive_kind(quote, candidate.get("kind")),
            "due_date": due,
            "extracted_due_date": due,
            "date_origin": date_origin if due else "missing",
            "weight_percent": weight,
            "weight_origin": "extracted" if weight is not None else "missing",
            "score_percent": score,
            "score_origin": score_origin,
            "status": "pending",
            "source_quote": quote,
            "year_origin": year_origin if due else "missing",
        })
    return label, items
