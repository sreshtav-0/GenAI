"""Thresholds and paths. No user text is read here."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "semester_desk.json"
TZ = "America/Los_Angeles"
SCHEMA_VERSION = 1
DEFAULT_SEMESTER_NAME = "Current semester"

KINDS = ("assignment", "exam", "quiz", "project", "other")
STATUSES = ("pending", "done")
WINDOW_DAYS = 14
COLLISION_ITEMS = 3
COLLISION_EXAMS = 2

MAX_TEXT_CHARS = 150_000
MAX_UPLOAD_BYTES = 2_000_000
MAX_PDF_PAGES = 30
MAX_COURSES = 20
MAX_ITEMS = 200
MAX_TITLE = 160
MAX_LINE = 2_000

WEIGHT_SUM_LOW, WEIGHT_SUM_HIGH = 99.5, 100.5
WEIGHT_TOLERANCE = 0.5

CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5")


def claude_key():
    return os.environ.get("CLAUDE_API_KEY", "").strip()
