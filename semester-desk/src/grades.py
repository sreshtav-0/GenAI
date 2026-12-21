"""Grade arithmetic. A missing score is not zero."""
from config import settings


def set_score(item, value):
    if value is None or (isinstance(value, str) and not value.strip()):
        item["score_percent"] = None
        item["score_origin"] = "missing"
        return
    if isinstance(value, bool):
        raise ValueError("score must be a number")
    try:
        score = float(str(value).strip().rstrip("%"))
    except ValueError:
        raise ValueError("score must be a number")
    if score != score or not 0 <= score <= 100:
        raise ValueError("score must be between 0 and 100")
    item["score_percent"] = score
    item["score_origin"] = "user"


def course_grade(course):
    weighted = [item for item in course["items"] if item.get("weight_percent") is not None]
    stated = sum(item["weight_percent"] for item in weighted)
    scored_items = [item for item in weighted if item.get("score_percent") is not None]
    scored = sum(item["weight_percent"] for item in scored_items)
    points = sum(item["score_percent"] / 100 * item["weight_percent"] for item in scored_items)
    estimate = round(points / scored * 100, 4) if scored > 0 else None
    warning = None
    if weighted and not settings.WEIGHT_SUM_LOW <= stated <= settings.WEIGHT_SUM_HIGH:
        warning = f"Weights sum to {stated:g}, not 100."
    return {
        "stated_weight": stated,
        "scored_weight": scored,
        "weighted_points": points,
        "estimate_on_scored_work": estimate,
        "estimate_text": "no score yet" if estimate is None else f"{estimate:.1f}%",
        "unscored_weight": stated - scored,
        "weights_warning": warning,
        "unscored_note": "Unscored weight is not treated as 0 or 100." if scored < stated else None,
        "is_course_grade_estimate": (
            abs(stated - scored) <= settings.WEIGHT_TOLERANCE
            and abs(stated - 100) <= settings.WEIGHT_TOLERANCE
        ),
    }
