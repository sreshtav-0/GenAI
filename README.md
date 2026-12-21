# Introduction (Python Foundations)

Ten scripts that build Python fluency before generative-AI work: language basics, operators, I/O, SQLite CRUD, core collections, performance intuition, and functions. Each `Intro#-genAI.py` file is a self-contained lesson with runnable examples.

**Key points:** Interpreted, dynamically typed Python; structured data from strings through sets; persistence with files, JSON, and SQLite; iteration and reusable functions.

## Files

### `Intro1-genAI.py`
Overview of Python traits (interpreted, high-level, OO/functional, dynamic typing, rich stdlib) plus `print` mechanics: `sep`, `end`, and formatted output with emoji literals. Establishes how scripts in this repo are meant to be run and read.

### `Intro2-genAi.py`
Operators: arithmetic, comparison, logical, membership, identity, assignment, and bitwise—with `copy` imported where mutability matters. Serves as reference when reading API and data-pipeline code later.

### `Intro3-genAI.py`
File I/O with context managers (`with open`), plus `json` and `sqlite3` imports for structured persistence. Includes a long sample text block used to practice reading, writing, and pretty-printing (`pprint`) data.

### `Intro4-genAI.py`
SQLite **CRUD** on a `users` table: `create_table`, insert, select, update, and delete via `sqlite3.connect`. Shows parameterized queries and schema creation with `IF NOT EXISTS`—the same DB patterns reused in homework branches.

### `Intro5-genAI.py`
Strings, lists, tuples, dictionaries, and sets: concatenation, repetition, indexing, and mutability contrasts. Printed section headers make it easy to jump to one collection type during review.

### `Intro6-genAI.py`
Lists vs tuples in practice (concatenation, repetition, mutability) and introduction to **`timeit`** / `random` for micro-benchmark intuition. Bridges toward async and performance topics in later branches.

### `Intro7-genAI.py`
Dictionary rules: unique immutable keys, ordered pairs, nested structures, and common access/update idioms. Example records (e.g. contact-like dicts) mirror JSON you will see from REST APIs.

### `Intro8-genAI.py`
Sets: uniqueness, unordered storage, and mutable set operations. Complements list/dict material when deduplicating or membership tests matter in data prep.

### `Intro9-genAI.py`
Iteration vocabulary (iterable vs iterator), `range`, `for`/`while`, and related control flow. Foundational for parsing API result lists and batching requests later.

### `Intro10-genAI.py`
Functions and the **DRY** principle: wrapping repeated blocks, modular error containment, and simple call patterns. Ends the introduction track before external API keys appear in `API_Fetching`.
