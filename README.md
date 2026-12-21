# StreamLit

A concept lab of **thirteen** `concept#.py` demos plus a sample **multipage** `Pages/` route and a CSV asset for charts. Numbers track lesson order from magic rendering through caching, inputs, media, layout, chat, and session state—not random filenames.

**Key points:** Progressive widgets (`st.write`, forms, charts, chat); `@st.cache_data`; `st.session_state`; multipage `Pages/about.py`; fetal-health CSV for realistic plots.

## Files

### `concept1.py`
**Streamlit magic**: bare `df`, literals, and Matplotlib figures at top level render without explicit `st.write`. Teaches implicit display rules and quick data previews.

### `concept2.py`
Playful **UI effects** (`st.balloons`, `st.snow`) and buttons with success messages. Lightweight introduction to interaction and feedback widgets.

### `concept3.py`
**Dataflow and caching**: slider input drives `@st.cache_data` expensive function; callback on button click. Shows rerun model and why cache decorators matter.

### `concept4.py`
**Text elements**: `title`, `header`, `subheader`, `write` with mixed types and limited HTML via `unsafe_allow_html`. Foundation for structuring app copy.

### `concept5.py`
**Tabular display**: `st.dataframe` and editable `st.data_editor` on a small people table. Introduces in-browser table editing.

### `concept6.py`
**Charts part 1**: area and simple charts from generated weather-like series. Begins the visualization track continued in `concept7.py`.

### `concept7.py`
**Charts part 2**: Altair, Seaborn, Plotly, Graphviz, and Matplotlib in one demo screen. Compares declarative vs imperative plotting inside Streamlit.

### `concept8.py`
**Input widgets**: buttons, forms, text/number inputs, sliders, select boxes, toggles, file upload, camera/audio, chat input, and more—grouped by widget family in comments.

### `concept9.py`
**Media and branding**: `st.logo`, `st.audio`, images/video, and related presentation widgets using assets under `StreamLit/Assets/`.

### `concept10.py`
**Chat UI**: `st.chat_message` roles (user/assistant/system) and `st.status` for long-running steps. Precursor to full chatbots in later branches.

### `concept11.py`
**Status callouts**: `success`, `info`, `warning`, `error`, and related feedback components with dividers. Documents visual emphasis patterns.

### `concept12.py`
**Layout and containers**: `st.columns`, `st.container`, CSS keyed styling, `st.expander`, and width/alignment options. Shows how to structure dense dashboards.

### `concept13.py`
**Caching and state**: user-defined functions in the UI, `@st.cache_data` / `st.session_state` patterns for persistent widget values across reruns. Capstone for interactive app behavior.

### `Pages/about.py`
Multipage **About** route (`st.title` / `st.write`) illustrating Streamlit’s `Pages/` navigation alongside root `concept*.py` scripts.

### `StreamLit/Assets/fetal_health.csv`
Tabular dataset (cardiotocography-style features) used as realistic input for chart concepts. Keeps examples grounded in numeric data rather than purely random series.
