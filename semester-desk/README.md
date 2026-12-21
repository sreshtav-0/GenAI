# Semester Desk

A two-week coursework board for several classes. Paste a syllabus, a gradebook, a CSV, JSON, or a calendar export. The app keeps a date or a weight only when that number is in the text, then shows what is due today with the weaker class first.

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pytest
streamlit run app.py
```

`CLAUDE_API_KEY` is optional. The local readers cover ordinary academic text. A model is called only when those readers find nothing, and only when the paste does not look like an instruction. Model output is accepted only when its quote is copied from the paste.

## What is protected

- Uploads are size-capped. The filename is not used as a path.
- HTML script blocks are removed. Null bytes and control characters are stripped.
- Lines that try to override instructions are skipped and are not sent to a model.
- A model cannot set a score. A score is stored only from a gradebook phrase such as `score: 92` or from a number you type.
- User text is shown as plain text, not as HTML.

No parser can honestly read every document a person might call academic data. Scans of handwriting, images of a whiteboard, and locked PDFs still need the text itself. When a date has no year and the heading has no term year, the app uses the nearest upcoming year and labels that date `inferred`.
