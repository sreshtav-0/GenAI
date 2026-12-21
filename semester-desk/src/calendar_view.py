"""Fourteen-day board, collisions, overdue and undated work."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from config import settings


def today_la(now=None):
    current = now or datetime.now(ZoneInfo(settings.TZ))
    return current.astimezone(ZoneInfo(settings.TZ)).date()


def flatten(semester):
    return [
        {"course_id": course["course_id"], "course": course["title"], "item": item}
        for course in semester["courses"]
        for item in course["items"]
    ]


def _due(row):
    raw = row["item"].get("due_date")
    return date.fromisoformat(raw) if raw else None


def collision_banners(rows):
    banners = []
    if len(rows) >= settings.COLLISION_ITEMS:
        banners.append(f"Collision: {len(rows)} items due")
    exams = sum(1 for row in rows if row["item"]["kind"] == "exam")
    if exams >= settings.COLLISION_EXAMS:
        banners.append(f"Collision: {exams} exams")
    return banners


def build_calendar(rows, today):
    days = []
    for offset in range(settings.WINDOW_DAYS):
        day = today + timedelta(days=offset)
        day_rows = [row for row in rows if _due(row) == day]
        days.append({"date": day, "rows": day_rows, "banners": collision_banners(day_rows)})
    return {
        "days": days,
        "overdue": sorted((row for row in rows if _due(row) and _due(row) < today), key=_due),
        "undated": [row for row in rows if _due(row) is None],
    }
