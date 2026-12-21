"""Today's reminder. Lower current course grade comes first, then larger grade share."""
from src.grades import course_grade


def _estimate(course):
    value = course_grade(course)["estimate_on_scored_work"]
    return value


def rank_today(semester, today):
    ranked = []
    for course in semester["courses"]:
        estimate = _estimate(course)
        for item in course["items"]:
            if item.get("status") != "pending" or item.get("due_date") != today.isoformat():
                continue
            share = item.get("weight_percent")
            ranked.append({
                "course_id": course["course_id"],
                "course": course["title"],
                "title": item["title"],
                "kind": item["kind"],
                "estimate": estimate,
                "share": share,
                "date_origin": item.get("date_origin"),
            })
    ranked.sort(key=lambda row: (
        row["estimate"] is None,
        row["estimate"] if row["estimate"] is not None else 0,
        -(row["share"] or 0),
        row["course"],
        row["title"],
    ))
    return ranked


def reminder_text(semester, today):
    rows = rank_today(semester, today)
    lines = [f"Today, {today:%A %B %d, %Y}"]
    if not rows:
        lines.append("Nothing is due today.")
        return "\n".join(lines), rows
    lines.append("Do the weaker class first. Within a class, a larger grade share comes first.")
    for number, row in enumerate(rows, 1):
        grade = "no score yet" if row["estimate"] is None else f"{row['estimate']:.1f}%"
        share = "weight missing" if row["share"] is None else f"{row['share']:g}% of the course"
        lines.append(f"{number}. {row['course']} ({grade}) — {row['title']} — {share}")
    return "\n".join(lines), rows
