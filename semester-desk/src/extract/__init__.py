from src.extract.parse_any import parse_academic
from src.extract import claude_extract
from src.sanitize import sanitize_text


def extract_course(text, today):
    """Local readers first. A model may fill gaps only when the text is not an instruction."""
    parsed = parse_academic(text, today)
    if parsed["items"] or parsed["model_blocked"]:
        return parsed
    clean, _warnings = sanitize_text(text)
    model = claude_extract.extract(clean, today)
    if model is None:
        return parsed
    label, items = model
    if not items:
        parsed["warnings"].append("The model returned nothing that matched the text.")
        return parsed
    parsed["term_label"] = label or parsed["term_label"]
    parsed["items"] = items
    parsed["method"] = "model, then checked against the text"
    return parsed
