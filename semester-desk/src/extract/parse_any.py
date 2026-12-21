"""Read many academic layouts locally. A model is never required."""
import csv
import io
import json
import re
from datetime import date

from src.extract.validate import (
    MONTHS, TERM_RE, derive_kind, inferred_year, quote_dates, validate,
)
from src.sanitize import looks_like_injection, sanitize_text

_DUE_WORD = re.compile(r"\b(due|deadline|by|on)\b", re.I)
_WEIGHT = re.compile(
    r"(?i)(?:worth\s*)?(\d+(?:\.\d+)?)\s*(?:%|percent\b)|"
    r"\((\d+(?:\.\d+)?)\s*%\)|"
    r"\b(\d+(?:\.\d+)?)\s*(?:points|pts)\b"
)
_SCORE = re.compile(
    r"(?i)\b(?:score|grade|earned)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*%?"
    r"(?:\s*/\s*(\d+(?:\.\d+)?))?"
)
_KIND_WORD = re.compile(
    r"\b(exam|midterm|final|quiz|project|assignment|homework|essay|lab|problem set)\b", re.I)


def _iso(year, month, day):
    try:
        return date(int(year), int(month), int(day)).isoformat()
    except (TypeError, ValueError):
        return None


def _pick_date(quote, today):
    found = quote_dates(quote)
    if not found:
        return None
    # Prefer a date that sits next to a due-word; otherwise the first valid date.
    due_at = None
    m = _DUE_WORD.search(quote)
    if m:
        due_at = m.end()
    ordered = found
    if due_at is not None:
        # quote_dates does not return spans; the textual order is already left to right.
        tail = quote[due_at:]
        tail_dates = quote_dates(tail)
        if tail_dates:
            ordered = tail_dates
    year, month, day = ordered[0]
    if not 1 <= month <= 12 or not 1 <= day <= 31:
        return None
    if year is None:
        header = TERM_RE.search(quote)
        if header:
            year = int(header[2])
        else:
            year = inferred_year(month, day, today)
    if year is None:
        return None
    return _iso(year, month, day)


def _weight_from(quote):
    m = _WEIGHT.search(quote)
    if not m:
        return None
    percent = m[1] or m[2]
    if percent is not None:
        value = float(percent)
        return value if 0 <= value <= 100 else None
    points = float(m[3])
    total = re.search(r"(?i)\bout of\s+(\d+(?:\.\d+)?)", quote)
    if total and float(total[1]) > 0:
        share = points / float(total[1]) * 100
        return share if 0 <= share <= 100 else None
    if 0 < points <= 100 and re.search(r"(?i)grade|weight|worth", quote):
        return points
    return None


def _score_from(quote):
    m = _SCORE.search(quote)
    if not m:
        return None
    earned = float(m[1])
    total = float(m[2]) if m[2] else None
    if total and total > 0:
        earned = earned / total * 100
    if 0 <= earned <= 100:
        return earned
    return None


def _title_from(quote, fallback):
    text = quote
    text = re.sub(r"(?i)\b(due|deadline)\b.*$", "", text)
    text = re.sub(r"\b\d{4}-\d{1,2}-\d{1,2}\b", "", text)
    text = re.sub(r"\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b", "", text)
    text = re.sub(
        r"(?i)\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s*\d{4})?",
        "", text)
    text = re.sub(r"(?i)\b\d+(?:\.\d+)?\s*(%|percent|points|pts)\b", "", text)
    text = re.sub(r"(?i)\b(score|grade|earned)\s*[:=]?\s*\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?", "", text)
    text = re.sub(r"(?i)\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b,?", "", text)
    text = re.sub(r"(?i)\([^)]*(?:grade|percent|%)[^)]*\)", "", text)
    text = re.sub(r"(?i)\bof (?:the |your )?(?:final )?grade\b", "", text)
    text = re.sub(r"[|\t,]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -:;—")
    text = re.sub(r"(?i)\s+\b(is|are|on|and)$", "", text).strip()
    return (text or fallback or "Course work")[:160]


def _candidate(quote, today, fallback_title=None):
    if looks_like_injection(quote):
        return None
    due = _pick_date(quote, today)
    weight = _weight_from(quote)
    score = _score_from(quote)
    if due is None and weight is None and not _KIND_WORD.search(quote):
        return None
    item = {
        "title": _title_from(quote, fallback_title),
        "kind": derive_kind(quote),
        "due_date": due,
        "weight_percent": weight,
        "source_quote": quote.strip()[:2000],
    }
    if score is not None:
        item["score_explicit"] = True
        item["score_percent"] = score
    return item


def _from_lines(text, today):
    found = []
    pending = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("---") or set(line) <= set("|-: "):
            continue
        if len(line) > 2000:
            line = line[:2000]
        cand = _candidate(line, today, pending)
        if cand and (cand.get("due_date") or cand.get("weight_percent") is not None):
            found.append(cand)
            pending = None
        elif len(line) <= 80 and not line.endswith("."):
            pending = line
    return found


def _from_delimited(text, today):
    found = []
    for raw in text.splitlines():
        line = raw.strip()
        if "|" not in line or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        quote = line
        if cells[0].upper() == "UNDATED":
            found.append({
                "title": cells[2] if len(cells) > 2 else cells[1],
                "kind": cells[1] if len(cells) > 2 else "other",
                "due_date": None,
                "weight_percent": cells[-1],
                "source_quote": quote,
            })
            continue
        cand = _candidate(quote, today)
        if cand:
            if len(cells) >= 4 and re.match(r"\d{4}-\d{2}-\d{2}", cells[0]):
                cand["title"] = cells[2]
                cand["kind"] = cells[1] if cells[1] in ("assignment", "exam", "quiz", "project", "other") else cand["kind"]
                cand["due_date"] = cells[0]
                cand["weight_percent"] = cells[3]
            found.append(cand)
    return found


def _from_csv(text, today):
    if text.count(",") < 2:
        return []
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except csv.Error:
        return []
    if len(rows) < 2:
        return []
    header = [c.strip().lower() for c in rows[0]]
    if not any(h in header for h in ("due", "due date", "date", "deadline")):
        return []

    def col(*names):
        for name in names:
            if name in header:
                return header.index(name)
        return None

    i_title = col("title", "name", "assignment", "item")
    i_due = col("due", "due date", "date", "deadline")
    i_weight = col("weight", "weight percent", "percent", "points")
    i_kind = col("kind", "type")
    if i_due is None:
        return []
    found = []
    for row in rows[1:]:
        if i_due >= len(row):
            continue
        title = row[i_title] if i_title is not None and i_title < len(row) else "Course work"
        due = row[i_due]
        weight = row[i_weight] if i_weight is not None and i_weight < len(row) else ""
        kind = row[i_kind] if i_kind is not None and i_kind < len(row) else ""
        quote = ",".join(cell.strip() for cell in row)
        found.append({
            "title": title or "Course work",
            "kind": kind or derive_kind(title),
            "due_date": _pick_date(due, today) or _pick_date(quote, today),
            "weight_percent": weight or _weight_from(quote),
            "source_quote": quote,
        })
    return found


def _from_json(text, today):
    stripped = text.strip()
    if not stripped.startswith(("{", "[")):
        return []
    try:
        data = json.loads(stripped)
    except json.JSONDecodeError:
        return []
    if isinstance(data, dict):
        data = data.get("assignments") or data.get("items") or data.get("coursework") or []
    if not isinstance(data, list):
        return []
    found = []
    for row in data:
        if not isinstance(row, dict):
            continue
        title = str(row.get("title") or row.get("name") or row.get("assignment") or "Course work")
        due = str(row.get("due_date") or row.get("due") or row.get("date") or "")
        weight = row.get("weight_percent", row.get("weight", row.get("percent")))
        at = text.lower().find(title.lower())
        quote = text[max(0, at): at + 400] if at >= 0 else ""
        if not quote:
            continue
        found.append({
            "title": title,
            "kind": row.get("kind") or row.get("type") or derive_kind(title),
            "due_date": _pick_date(due, today) or _pick_date(quote, today),
            "weight_percent": weight,
            "source_quote": quote,
        })
    return found


def _from_ics(text, today):
    if "BEGIN:VEVENT" not in text.upper():
        return []
    found = []
    for block in re.split(r"(?i)BEGIN:VEVENT", text)[1:]:
        summary = re.search(r"(?im)^SUMMARY:(.+)$", block)
        start = re.search(r"(?im)^DTSTART(?:;[^:]*)?:(\d{8})", block)
        if not summary or not start:
            continue
        stamp = start[1]
        due = _iso(stamp[:4], stamp[4:6], stamp[6:8])
        title = summary[1].strip()
        found.append({
            "title": title,
            "kind": derive_kind(title),
            "due_date": due,
            "weight_percent": _weight_from(block),
            "source_quote": block.strip()[:2000],
        })
    return found


def parse_academic(raw, today):
    """Return term label, items, warnings, and which reader won."""
    text, warnings = sanitize_text(raw)
    if looks_like_injection(text):
        warnings.append("A model was not called.")
    readers = (
        ("json", _from_json),
        ("calendar", _from_ics),
        ("table", _from_delimited),
        ("csv", _from_csv),
        ("lines", _from_lines),
    )
    best_name, best_items, best_label = "lines", [], None
    best_key = (-1, -1)
    for name, reader in readers:
        label, items = validate(reader(text, today), text, today)
        dated = sum(1 for item in items if item["due_date"])
        key = (dated, len(items))
        if key > best_key:
            best_key = key
            best_name, best_items, best_label = name, items, label
    if not best_items:
        warnings.append("No dated coursework could be read. Add a date and a weight on the same line.")
    return {
        "term_label": best_label,
        "items": best_items,
        "warnings": warnings,
        "method": best_name,
        "model_blocked": looks_like_injection(text),
    }
