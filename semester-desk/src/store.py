"""One local JSON file. User text never chooses the file path."""
import json
import os
import tempfile
import uuid
from datetime import date

from config import settings

_UNSET = object()
NO_SAVED = "No saved semester yet."
_ITEM_KEYS = (
    "item_id", "title", "kind", "due_date", "extracted_due_date", "date_origin",
    "weight_percent", "weight_origin", "score_percent", "score_origin", "status",
    "source_quote", "year_origin",
)


def empty_semester():
    return {
        "schema_version": settings.SCHEMA_VERSION,
        "semester_name": settings.DEFAULT_SEMESTER_NAME,
        "courses": [],
    }


def _valid(data):
    if not isinstance(data, dict) or data.get("schema_version") != settings.SCHEMA_VERSION:
        return False
    if not isinstance(data.get("semester_name"), str) or not isinstance(data.get("courses"), list):
        return False
    if len(data["courses"]) > settings.MAX_COURSES:
        return False
    for course in data["courses"]:
        if not isinstance(course, dict) or not isinstance(course.get("items"), list):
            return False
        if len(course["items"]) > settings.MAX_ITEMS:
            return False
        if not all(key in course for key in ("course_id", "title", "source_text", "term_label")):
            return False
        for item in course["items"]:
            if not isinstance(item, dict) or not all(key in item for key in _ITEM_KEYS):
                return False
            if item["kind"] not in settings.KINDS or item["status"] not in settings.STATUSES:
                return False
    return True


def load(path=None):
    path = path or settings.DATA_PATH
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return empty_semester(), NO_SAVED
    return (data, None) if _valid(data) else (empty_semester(), NO_SAVED)


def save(semester, path=None):
    path = str(path or settings.DATA_PATH)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path) or ".", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(semester, handle, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def new_course(title, source_text, term_label, items):
    return {
        "course_id": uuid.uuid4().hex[:8],
        "title": str(title).strip()[: settings.MAX_TITLE] or "Untitled course",
        "source_text": source_text,
        "term_label": term_label,
        "items": items,
    }


def _num(value, name):
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number")
    try:
        number = float(str(value).strip().rstrip("%"))
    except ValueError:
        raise ValueError(f"{name} must be a number")
    if number != number or not 0 <= number <= 100:
        raise ValueError(f"{name} must be between 0 and 100")
    return number


def _date(value):
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if isinstance(value, date):
        return value.isoformat()
    try:
        return date.fromisoformat(str(value).strip()).isoformat()
    except ValueError:
        raise ValueError("date must be YYYY-MM-DD")


def edit_item(item, title=_UNSET, kind=_UNSET, due_date=_UNSET, weight_percent=_UNSET, status=_UNSET):
    changes = {}
    if title is not _UNSET:
        if not str(title).strip():
            raise ValueError("title cannot be empty")
        changes["title"] = str(title).strip()[: settings.MAX_TITLE]
    if kind is not _UNSET:
        if kind not in settings.KINDS:
            raise ValueError("unknown kind")
        changes["kind"] = kind
    if status is not _UNSET:
        if status not in settings.STATUSES:
            raise ValueError("unknown status")
        changes["status"] = status
    if due_date is not _UNSET:
        changes["due_date"] = _date(due_date)
    if weight_percent is not _UNSET:
        changes["weight_percent"] = _num(weight_percent, "weight")
    for key in ("title", "kind", "status"):
        if key in changes:
            item[key] = changes[key]
    if "due_date" in changes:
        item["due_date"] = changes["due_date"]
        item["date_origin"] = "user_edit" if changes["due_date"] else "missing"
    if "weight_percent" in changes:
        item["weight_percent"] = changes["weight_percent"]
        item["weight_origin"] = "user_edit" if changes["weight_percent"] is not None else "missing"


def delete_course(semester, course_id):
    semester["courses"] = [course for course in semester["courses"] if course["course_id"] != course_id]


def edited_note(item):
    extracted = item.get("extracted_due_date")
    if extracted is not None and item.get("due_date") != extracted:
        return f"edited, was {extracted}"
    return None
