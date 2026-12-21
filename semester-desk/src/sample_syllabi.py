"""Sample courses in ordinary sentences, dated from a provided today."""
from datetime import timedelta


def build_samples(today):
    def d(offset):
        return (today + timedelta(days=offset)).isoformat()

    cs = "\n".join([
        "Fall 2026",
        "CS 120 Introduction to Programming",
        f"Quiz 1 score: 92 due {d(-3)} worth 10%.",
        f"Problem set 1 is due {d(2)} and is worth 10%.",
        f"Midterm exam due {d(4)}, worth 25%.",
        f"Lab report due {d(0)} (20%).",
        f"Essay 1 due {d(6)}, worth 15%.",
    ])
    hist = "\n".join([
        "HIST 210 Modern History",
        f"Reading quiz score: 71 due {d(-2)} worth 10%.",
        f"Primary source due {d(0)} and is worth 15%.",
        f"Essay draft due {d(4)}, worth 20%.",
        f"Final project due {d(9)}, worth 25%.",
    ])
    return [
        {"title": "CS 120 Introduction to Programming", "text": cs},
        {"title": "HIST 210 Modern History", "text": hist},
    ]
