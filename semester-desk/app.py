"""Semester Desk layout. Rules live in src/."""
import streamlit as st

from config import settings
from src import store
from src.calendar_view import build_calendar, flatten, today_la
from src.extract import extract_course
from src.grades import course_grade, set_score
from src.ingest import read_upload
from src.reminder import reminder_text
from src.sample_syllabi import build_samples
from src.sanitize import neutralize_markup

st.set_page_config(page_title="Semester Desk", layout="wide")
st.markdown(
    """
    <style>
    div[data-testid="stVerticalBlockBorderWrapper"] { min-height: 8rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

today = today_la()
if "semester" not in st.session_state:
    st.session_state.semester, st.session_state.load_msg = store.load()
    st.session_state.ver = 0
    st.session_state.flash = []
semester = st.session_state.semester
version = st.session_state.ver


def commit(message=None, level="success"):
    store.save(semester)
    st.session_state.ver += 1
    if message:
        st.session_state.flash.append((level, message))
    st.rerun()


def show(text, limit=140):
    return neutralize_markup(text, limit)


st.title("Semester Desk")
st.caption("Next two weeks, with today's work ordered by the weaker class and the larger grade share.")
for level, message in st.session_state.flash:
    getattr(st, level)(message)
st.session_state.flash = []
if st.session_state.load_msg and not semester["courses"]:
    st.info(st.session_state.load_msg)

text, ranked = reminder_text(semester, today)
st.header("Today's reminder")
with st.container(border=True):
    if not ranked:
        st.write("Nothing is due today.")
    else:
        st.write("The class with the lower current grade comes first. A larger share of that grade comes next.")
        for number, row in enumerate(ranked, 1):
            grade = "no score yet" if row["estimate"] is None else f"{row['estimate']:.1f}%"
            share = "weight missing" if row["share"] is None else f"{row['share']:g}% of the course grade"
            st.text(f"{number}. {show(row['course'], 80)} ({grade}) — {show(row['title'])} — {share}")
    st.caption("Copy the reminder")
    st.code(text, language=None)

rows = flatten(semester)
calendar = build_calendar(rows, today)
st.header("Next 14 days")
if not semester["courses"]:
    st.write("Paste a syllabus or load the sample semester.")
else:
    for week in (calendar["days"][:7], calendar["days"][7:]):
        columns = st.columns(7)
        for column, day in zip(columns, week):
            with column:
                with st.container(border=True):
                    label = day["date"].strftime("%a %m/%d")
                    if day["date"] == today:
                        label += " · today"
                    st.markdown(f"**{label}**")
                    for banner in day["banners"]:
                        st.caption(banner)
                    if not day["rows"]:
                        st.caption("—")
                    for row in day["rows"]:
                        item = row["item"]
                        share = "—" if item["weight_percent"] is None else f"{item['weight_percent']:g}%"
                        st.text(f"{show(item['title'], 48)}")
                        st.caption(f"{show(row['course'], 40)} · {share}")

left, right = st.columns(2)
with left:
    st.subheader("Overdue")
    if not calendar["overdue"]:
        st.caption("None.")
    for row in calendar["overdue"]:
        st.text(f"{row['item']['due_date']}  {show(row['course'], 40)}  {show(row['item']['title'])}")
with right:
    st.subheader("Undated")
    if not calendar["undated"]:
        st.caption("None.")
    for row in calendar["undated"]:
        st.text(f"{show(row['course'], 40)}  {show(row['item']['title'])}")

st.header("Add a course")
title = st.text_input("Course title", key=f"title_{version}")
syllabus = st.text_area("Syllabus, gradebook, CSV, JSON, or calendar text", height=180, key=f"text_{version}")
upload = st.file_uploader("Or upload a .txt, .csv, .json, .ics, .md, or .pdf", key=f"file_{version}")
add, sample = st.columns(2)
if add.button("Read coursework"):
    body = syllabus
    notes = []
    if upload is not None:
        try:
            body, notes = read_upload(upload.name, upload.getvalue())
        except ValueError as exc:
            st.warning(str(exc))
            body = ""
    if not title.strip() or not str(body).strip():
        st.warning("Enter a course title and provide academic text.")
    elif len(semester["courses"]) >= settings.MAX_COURSES:
        st.warning("Course limit reached.")
    else:
        parsed = extract_course(body, today)
        semester["courses"].append(store.new_course(title.strip(), body, parsed["term_label"], parsed["items"]))
        detail = f"Read {len(parsed['items'])} items with the {parsed['method']} reader."
        if notes or parsed["warnings"]:
            detail += " " + " ".join(notes + parsed["warnings"])
        commit(detail, "success" if parsed["items"] else "warning")

with sample:
    confirm = st.checkbox("Replace the current workspace with the sample semester")
    if st.button("Load sample semester"):
        if not confirm:
            st.warning("Tick the confirm box first.")
        else:
            semester["courses"] = []
            for course in build_samples(today):
                parsed = extract_course(course["text"], today)
                semester["courses"].append(
                    store.new_course(course["title"], course["text"], parsed["term_label"], parsed["items"])
                )
            commit("Sample semester loaded.")

st.header("Grades and edits")
if not semester["courses"]:
    st.write("Paste a syllabus or load the sample semester.")
for course in list(semester["courses"]):
    grade = course_grade(course)
    st.subheader(show(course["title"]))
    metrics = st.columns(4)
    metrics[0].metric("Current grade", grade["estimate_text"])
    metrics[1].metric("Stated weight", f"{grade['stated_weight']:g}")
    metrics[2].metric("Weighted points", f"{grade['weighted_points']:.1f}")
    metrics[3].metric("Unscored weight", f"{grade['unscored_weight']:g}")
    if grade["weights_warning"]:
        st.warning(grade["weights_warning"])
    if grade["unscored_note"]:
        st.caption(grade["unscored_note"])
    with st.form(f"form_{course['course_id']}_{version}"):
        edited = {}
        for item in course["items"]:
            key = f"{item['item_id']}_{version}"
            cols = st.columns([3, 2, 2, 2, 2])
            edited[item["item_id"]] = {
                "title": cols[0].text_input("Title", item["title"], key=f"t_{key}", label_visibility="collapsed"),
                "kind": cols[1].selectbox(
                    "Kind", settings.KINDS, settings.KINDS.index(item["kind"]),
                    key=f"k_{key}", label_visibility="collapsed"),
                "due": cols[2].text_input("Due", item["due_date"] or "", key=f"d_{key}", label_visibility="collapsed"),
                "weight": cols[3].text_input(
                    "Weight", "" if item["weight_percent"] is None else f"{item['weight_percent']:g}",
                    key=f"w_{key}", label_visibility="collapsed"),
                "score": cols[4].text_input(
                    "Score", "" if item["score_percent"] is None else f"{item['score_percent']:g}",
                    key=f"s_{key}", label_visibility="collapsed"),
            }
            origin = item["date_origin"]
            note = store.edited_note(item)
            cols[2].caption(origin + (f" — {note}" if note else ""))
        saved = st.form_submit_button("Save edits")
    if saved:
        errors = []
        changed = False
        for item in course["items"]:
            widget = edited[item["item_id"]]
            changes = {}
            if widget["title"].strip() != item["title"]:
                changes["title"] = widget["title"]
            if widget["kind"] != item["kind"]:
                changes["kind"] = widget["kind"]
            if widget["due"].strip() != (item["due_date"] or ""):
                changes["due_date"] = widget["due"]
            current_weight = "" if item["weight_percent"] is None else f"{item['weight_percent']:g}"
            if widget["weight"].strip() != current_weight:
                changes["weight_percent"] = widget["weight"]
            try:
                if changes:
                    store.edit_item(item, **changes)
                    changed = True
            except ValueError as exc:
                errors.append(f"{item['title']}: {exc}")
            current_score = "" if item["score_percent"] is None else f"{item['score_percent']:g}"
            if widget["score"].strip() != current_score:
                try:
                    set_score(item, widget["score"])
                    changed = True
                except ValueError as exc:
                    errors.append(f"{item['title']} score: {exc}")
        for error in errors:
            st.session_state.flash.append(("error", error))
        if changed or errors:
            if changed:
                commit()
            else:
                st.rerun()
    if st.button("Remove course", key=f"del_{course['course_id']}_{version}"):
        store.delete_course(semester, course["course_id"])
        commit("Course removed.")

st.divider()
st.caption(
    "Dates and weights are kept only when they appear in the text you gave. "
    "Instruction-like text is not sent to a model and cannot set a grade. "
    "A blank score is not a zero. This is not the instructor's grade."
)
