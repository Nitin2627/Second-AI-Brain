# SecondSelf — Phase-Wise Implementation Plan

> **Companion docs:** [PROBLEM_STATEMENT.md](./PROBLEM_STATEMENT.md) · [ARCHITECTURE.md](./ARCHITECTURE.md)

This document is the **execution playbook** for building SecondSelf over 4 weeks. Each phase is self-contained: ship it, test it on **your own real data**, then use its output as input for the next phase.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Prerequisites (Before Phase 1)](#2-prerequisites-before-phase-1)
3. [Phase 1 — The Archivist (Week 1)](#3-phase-1--the-archivist-week-1)
4. [Phase 2 — The Librarian (Week 2)](#4-phase-2--the-librarian-week-2)
5. [Phase 3 — The Cartographer (Week 3)](#5-phase-3--the-cartographer-week-3)
6. [Phase 4 — The Oracle (Week 4)](#6-phase-4--the-oracle-week-4)
7. [Cross-Phase Timeline](#7-cross-phase-timeline)
8. [Risk Register & Mitigations](#8-risk-register--mitigations)
9. [Final Launch Checklist](#9-final-launch-checklist)

---

## 1. Overview

### Build sequence

```mermaid
flowchart LR
    P1["Phase 1<br/>Capture"] --> P2["Phase 2<br/>Organize"]
    P2 --> P3["Phase 3<br/>Visualize"]
    P3 --> P4["Phase 4<br/>Ask + Deploy"]
```

| Phase | Codename | Duration | Primary output |
|-------|----------|----------|----------------|
| 1 | The Archivist | Week 1 | `raw/` + capture CLI |
| 2 | The Librarian | Week 2 | `wiki/` + embeddings + auto-links |
| 3 | The Cartographer | Week 3 | `data/graph.json` + interactive graph |
| 4 | The Oracle | Week 4 | `ask()` + Streamlit app + public URL |

### Golden rules

- **Real data only** — use your own notes, links, and files; not lorem ipsum fixtures.
- **One phase at a time** — do not start Phase 2 until Phase 1 acceptance criteria pass.
- **Filesystem is truth** — if it's not in `raw/`, `wiki/`, or `data/`, it doesn't exist.
- **Extend, don't rewrite** — each phase adds modules; prior code stays working.

---

## 2. Prerequisites (Before Phase 1)

Complete this setup **once** before writing capture code.

### 2.1 Environment setup

| Step | Action | Verification |
|------|--------|--------------|
| 1 | Install Python 3.11+ | `python --version` |
| 2 | Create project root + virtual env | `python -m venv .venv` |
| 3 | Activate venv | `.venv\Scripts\activate` (Windows) |
| 4 | Create `requirements.txt` (minimal for Phase 1) | File exists |
| 5 | Install deps | `pip install -r requirements.txt` |

**Phase 1 minimal `requirements.txt`:**

```
python-dotenv>=1.0.0
typer>=0.12.0
requests>=2.31.0
beautifulsoup4>=4.12.0
pypdf>=4.0.0
pytest>=8.0.0
```

### 2.2 Repository scaffolding

Create empty structure (folders only — no logic yet):

```bash
mkdir raw wiki data src src/capture src/utils tests scripts app
mkdir wiki/Projects wiki/Areas wiki/Resources wiki/Archives
touch src/__init__.py src/capture/__init__.py src/utils/__init__.py
```

Add placeholder files:

| File | Purpose |
|------|---------|
| `.gitignore` | Ignore `.venv/`, `__pycache__/`, `.env`, `data/embeddings/*.npy` |
| `.env.example` | `GROQ_API_KEY=` (needed Phase 2+) |
| `README.md` | One-liner + how to run capture (update each phase) |

### 2.3 Accounts & keys (prepare early)

| Service | Needed from | Action |
|---------|-------------|--------|
| Groq | Phase 2 | Sign up at [console.groq.com](https://console.groq.com), create API key |
| GitHub | Phase 4 | Repo for Streamlit Cloud deploy |
| Streamlit Cloud | Phase 4 | Connect GitHub, configure secrets |

**Exit criteria:** venv active, folders exist, git initialized, `.gitignore` in place.

---

## 3. Phase 1 — The Archivist (Week 1)

**Goal:** One command captures any note, link, or file into `raw/` with timestamp + unique ID.

**Badge:** 🏛️ The Archivist  
**Deliverable:** Ship the Capture Pipeline

### 3.1 Phase breakdown

```mermaid
flowchart TB
    S1["1.1 Scaffolding"] --> S2["1.2 Utils"]
    S2 --> S3["1.3 Detectors"]
    S3 --> S4["1.4 Storage"]
    S4 --> S5["1.5 CLI"]
    S5 --> S6["1.6 Tests"]
    S6 --> S7["1.7 Real captures"]
```

---

### Step 1.1 — Config & paths (Day 1)

**Files to create:**

- `src/config.py`

**Tasks:**

- [ ] Define `ROOT`, `RAW_DIR`, `WIKI_DIR`, `DATA_DIR` as `pathlib.Path`
- [ ] Add helper `ensure_dirs()` to create folders if missing
- [ ] Set constants: `MAX_FILE_SIZE_MB = 10`

**Verification:** `python -c "from src.config import RAW_DIR; print(RAW_DIR.exists())"`

---

### Step 1.2 — Utility modules (Day 1)

**Files to create:**

- `src/utils/ids.py` — `generate_id() -> str` (UUID v4)
- `src/utils/timestamps.py` — `utc_now() -> str` (ISO 8601)
- `src/utils/text_extract.py` — stubs for URL + PDF (implement in 1.3)

**Tasks:**

- [ ] UUID returns full v4 string
- [ ] Timestamp is UTC, filesystem-safe filename variant (`2026-07-30T10-15-30Z`)
- [ ] Add `content_hash(text: str) -> str` (SHA-256) for dedup later

---

### Step 1.3 — Input detectors & normalizers (Day 2)

**Files to create:**

- `src/capture/detectors.py`

**Tasks:**

| Input type | Detection | Normalization |
|------------|-----------|---------------|
| Note | Positional CLI text | Store as plain text |
| Link | `--url` flag | Fetch with `requests`, parse title + snippet via BeautifulSoup |
| File | `--file` path | Copy bytes; if PDF, extract text via `pypdf` into sidecar |

- [ ] Validate URL scheme (`http`/`https` only)
- [ ] Reject files over `MAX_FILE_SIZE_MB`
- [ ] Return a unified `CaptureInput` dataclass: `type`, `content`, `original_filename`, `url` (optional)

**Security:** Block localhost/private IP URLs (basic SSRF guard).

---

### Step 1.4 — Storage layer (Day 2)

**Files to create:**

- `src/capture/storage.py`

**Tasks:**

- [ ] Filename format: `{timestamp}_{short_uuid}.{ext}`
- [ ] Write content file to `raw/`
- [ ] Write sidecar `{filename}.meta.json` with full metadata:

```json
{
  "id": "...",
  "timestamp": "...",
  "type": "note | link | file",
  "source": "cli",
  "original_filename": null,
  "content_hash": "sha256:...",
  "processed": false
}
```

- [ ] Never overwrite — raise or suffix if collision (shouldn't happen with UUID)
- [ ] Return `CaptureResult(id, path, meta_path)`

---

### Step 1.5 — CLI entry point (Day 3)

**Files to create:**

- `src/capture/capture.py`

**Tasks:**

- [ ] Use `typer` or `argparse` with mutually exclusive input modes:
  - `capture "text note"`
  - `capture --url "https://..."`
  - `capture --file "./doc.pdf"`
- [ ] Wire: detect → normalize → store → print result
- [ ] Exit code 0 on success, 1 on validation error

**Commands to support:**

```bash
python -m src.capture.capture "Remember to review PARA method"
python -m src.capture.capture --url "https://example.com/article"
python -m src.capture.capture --file "./papers/attention.pdf"
```

---

### Step 1.6 — Unit tests (Day 3)

**Files to create:**

- `tests/test_capture.py`

**Tasks:**

- [ ] Test note capture creates file + meta with id and timestamp
- [ ] Test file capture copies binary and sets `type: file`
- [ ] Test URL capture mocks HTTP response
- [ ] Test duplicate-safe writes (unique IDs)

**Run:** `pytest tests/test_capture.py -v`

---

### Step 1.7 — Real-data capture sprint (Day 4–5)

**Tasks:**

Capture **10+ real items** from your scattered knowledge:

| # | Type | Example source |
|---|------|----------------|
| 1–4 | Notes | Ideas, todos, meeting notes |
| 5–7 | Links | Saved articles, docs, GitHub repos |
| 8–10+ | Files | PDFs, markdown exports, screenshots with text |

- [ ] Mix of all three types (note, link, file)
- [ ] Inspect `raw/` — every item has `.meta.json` with id + timestamp
- [ ] Commit code; **do not commit `.env`**; optionally gitignore large binaries in `raw/`

---

### Phase 1 acceptance checklist

Maps to [PROBLEM_STATEMENT.md](./PROBLEM_STATEMENT.md#week-1--the-archivist-capture-everything-lose-nothing).

- [ ] `raw/` and `wiki/` folder structure exists
- [ ] One command captures a note, a link, AND a file
- [ ] Every capture has a timestamp + unique ID
- [ ] 10+ real items captured

**Phase 1 done when:** All four boxes checked + tests pass.

---

## 4. Phase 2 — The Librarian (Week 2)

**Goal:** Auto-classify raw captures (PARA + tags + summary), embed them, and auto-link related notes in `wiki/`.

**Badge:** 📚 The Librarian  
**Deliverable:** Ship the Self-Organizing Wiki  
**Input:** Phase 1 `raw/` (10+ items)  
**Output:** `wiki/` (15+ organized, linked notes) + `data/embeddings/`

### 4.1 Phase breakdown

```mermaid
flowchart TB
    S1["2.1 Config + deps"] --> S2["2.2 Classifier"]
    S2 --> S3["2.3 Wiki writer"]
    S3 --> S4["2.4 Embedder"]
    S4 --> S5["2.5 Linker"]
    S5 --> S6["2.6 Pipeline"]
    S6 --> S7["2.7 Batch run"]
```

---

### Step 2.1 — Extend config & dependencies (Day 1)

**Update:**

- `requirements.txt` — add `groq`, `sentence-transformers`, `numpy`, `scikit-learn`, `pyyaml`
- `.env` — set `GROQ_API_KEY`
- `src/config.py` — add:

```python
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
SIMILARITY_THRESHOLD = 0.75
MAX_LINKS_PER_NOTE = 5
LLM_MODEL = "llama-3.1-8b-instant"
PARA_FOLDERS = ["Projects", "Areas", "Resources", "Archives"]
```

**Tasks:**

- [ ] `pip install -r requirements.txt`
- [ ] Verify Groq key: quick smoke call
- [ ] Pre-download embedding model (slow first run):

```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

---

### Step 2.2 — Classifier (Day 1–2)

**Files to create:**

- `src/organize/__init__.py`
- `src/organize/classifier.py`

**Tasks:**

- [ ] Define `Classification` dataclass: `para`, `tags`, `summary`, `title`
- [ ] Build system prompt explaining PARA with examples
- [ ] User prompt: raw capture text (truncate ~3000 chars)
- [ ] Parse JSON response from Groq Llama 3
- [ ] Retry on 429 with exponential backoff (3 attempts)
- [ ] Fallback on failure: `para=Resources`, `tags=[]`, `summary=first line`

**Function contract:**

```python
def classify(text: str) -> Classification: ...
```

**Test:** `tests/test_classifier.py` with mocked Groq response.

---

### Step 2.3 — Wiki writer (Day 2)

**Files to create:**

- `src/organize/wiki_writer.py`

**Tasks:**

- [ ] Slugify title → filename (`my-great-idea.md`)
- [ ] Write to `wiki/{PARA}/{slug}.md` with YAML frontmatter
- [ ] Body: title heading + original content + empty `## Related` section
- [ ] Store `raw_id` in frontmatter for idempotent pipeline
- [ ] Handle slug collision (append short id suffix)

**Output schema:** See [ARCHITECTURE.md §4.2](./ARCHITECTURE.md#42-wiki-note-wikiparaslugmd).

---

### Step 2.4 — Embedder (Day 3)

**Files to create:**

- `src/organize/embedder.py`

**Tasks:**

- [ ] Load model once (module-level singleton or `@lru_cache`)
- [ ] `embed(text: str) -> np.ndarray`
- [ ] `embed_note(title, summary, body) -> np.ndarray` — concatenate fields
- [ ] Persist vectors to `data/embeddings/{note_id}.npy`
- [ ] Maintain `data/index.json` — note_id → `{path, para, tags, summary}`

---

### Step 2.5 — Linker (Day 3–4)

**Files to create:**

- `src/organize/linker.py`

**Tasks:**

- [ ] Load all existing embeddings from `data/embeddings/`
- [ ] `find_links(note_id, vector) -> list[tuple[note_id, score]]`
- [ ] Filter: `score >= SIMILARITY_THRESHOLD`, exclude self, cap at `MAX_LINKS_PER_NOTE`
- [ ] Update both notes' `## Related` with `[[slug]]` wikilinks
- [ ] Update frontmatter `links: [...]` array
- [ ] Set `links_computed_at` to avoid redundant re-linking

**Tuning tip:** If too many links, raise threshold to 0.80; if too few, lower to 0.70.

---

### Step 2.6 — Pipeline orchestrator (Day 4)

**Files to create:**

- `src/organize/pipeline.py`
- `scripts/organize_all.py`

**Per raw item:**

1. Read `raw/*.meta.json` where `processed == false`
2. Load raw content
3. `classify()` → `write_wiki_note()`
4. `embed_note()` → save vector
5. `find_links()` → update wikilinks
6. Set `processed: true` in raw meta

**Commands:**

```bash
python -m src.organize.pipeline              # process all unprocessed
python -m src.organize.pipeline --id UUID    # single item
python scripts/organize_all.py               # convenience wrapper
```

---

### Step 2.7 — Batch run on real data (Day 5)

**Tasks:**

- [ ] Capture 5+ **additional** raw items (total 15+ before organize)
- [ ] Run full pipeline on all unprocessed raw items
- [ ] Manually inspect 3–5 wiki notes — sensible PARA, tags, summaries
- [ ] Confirm at least 2–3 auto-links between genuinely related notes
- [ ] Run `tests/test_classifier.py`, `tests/test_linker.py`

---

### Phase 2 acceptance checklist

- [ ] Any raw capture → category + tags + summary automatically
- [ ] PARA categorization working (notes in correct subfolders)
- [ ] Embeddings computed per note (`data/embeddings/` populated)
- [ ] Related notes auto-linked (no manual tagging)
- [ ] Runs on 15+ real items → organized `wiki/`

**Phase 2 done when:** All five boxes checked + pipeline re-runnable without duplicates.

---

## 5. Phase 3 — The Cartographer (Week 3)

**Goal:** Convert `wiki/` into `data/graph.json` and render an interactive force-directed graph.

**Badge:** 🗺️ The Cartographer  
**Deliverable:** Ship the Living Brain  
**Input:** Phase 2 `wiki/` + links  
**Output:** `data/graph.json` + working graph UI (standalone HTML first, Streamlit in Phase 4)

### 5.1 Phase breakdown

```mermaid
flowchart TB
    S1["3.1 Parser"] --> S2["3.2 Builder"]
    S2 --> S3["3.3 Export"]
    S3 --> S4["3.4 Standalone graph"]
    S4 --> S5["3.5 Polish"]
```

---

### Step 3.1 — Wiki parser (Day 1)

**Files to create:**

- `src/graph/__init__.py`
- `src/graph/parser.py`

**Tasks:**

- [ ] Parse YAML frontmatter + markdown body (`python-frontmatter` or manual split)
- [ ] Extract `[[wikilink]]` patterns via regex
- [ ] Build slug → note_id map from all wiki files
- [ ] Return `WikiNote` objects with: `id`, `label`, `para`, `tags`, `summary`, `links`, `body_preview`

---

### Step 3.2 — Graph builder (Day 1–2)

**Files to create:**

- `src/graph/builder.py`

**Tasks:**

- [ ] Each note → node `{id, label, para, tags, summary, path}`
- [ ] Each wikilink → edge `{source, target, type: "wikilink"}`
- [ ] Deduplicate undirected edges (A→B and B→A → one edge)
- [ ] Optional: attach `weight` from embedding similarity if in frontmatter
- [ ] Optional: node size = degree (link count)

**Function contract:**

```python
def build_graph(wiki_dir: Path) -> Graph: ...
```

---

### Step 3.3 — JSON export (Day 2)

**Files to create:**

- `src/graph/export.py`
- `scripts/rebuild_graph.py`

**Tasks:**

- [ ] `build_graph()` → write `data/graph.json`
- [ ] Validate JSON schema (nodes/edges arrays, required fields)
- [ ] Print summary: `N nodes, M edges`

**Command:**

```bash
python -m src.graph.export
# or
python scripts/rebuild_graph.py
```

**Test:** `tests/test_graph_builder.py` — node count == wiki file count.

---

### Step 3.4 — Interactive graph UI (Day 3–4)

**Files to create:**

- `frontend/graph.html` — standalone dev page
- `app/components/graph_view.py` — Streamlit wrapper (stub ok; full wiring in Phase 4)

**Use vis-network (recommended):**

| Feature | Implementation |
|---------|----------------|
| Load data | Fetch or inline `graph.json` |
| Force layout | `physics: { enabled: true, barnesHut: {...} }` |
| PARA colors | `Projects=blue, Areas=green, Resources=orange, Archives=gray` |
| Hover | Show summary + tags in tooltip |
| Drag + zoom | Default vis-network interactions |
| Pulse effect | CSS `@keyframes` on node border opacity |

**Day 3 task:** Open `frontend/graph.html` in browser with your real `graph.json`.

**Day 4 task:** Embed same HTML/JS in Streamlit via `st.components.v1.html()`.

---

### Step 3.5 — Visual polish & validation (Day 5)

**Tasks:**

- [ ] Graph renders all 15+ notes as nodes
- [ ] Edges visible between auto-linked notes
- [ ] Hover shows meaningful content (not empty)
- [ ] Drag a node — graph re-settles; zoom in/out works
- [ ] Re-run export after adding new wiki notes — graph updates

---

### Phase 3 acceptance checklist

- [ ] Script builds nodes + edges from notes and exports clean JSON
- [ ] Interactive force-directed graph renders from that JSON
- [ ] Hover reveals note content
- [ ] Drag + zoom work
- [ ] Built from your real notes, not dummy data

**Phase 3 done when:** All five boxes checked + `data/graph.json` regenerates cleanly.

---

## 6. Phase 4 — The Oracle (Week 4)

**Goal:** RAG-powered `ask()` over your notes, unified Streamlit app, deployed public URL.

**Badge:** 🔮 The Oracle  
**Deliverable:** Ship SecondSelf (final product)  
**Input:** Phase 2 `wiki/` + embeddings; Phase 3 graph  
**Output:** Live app at public URL

### 6.1 Phase breakdown

```mermaid
flowchart TB
    S1["4.1 Retriever"] --> S2["4.2 ask()"]
    S2 --> S3["4.3 Streamlit UI"]
    S3 --> S4["4.4 Integrate graph"]
    S4 --> S5["4.5 E2E test"]
    S5 --> S6["4.6 Deploy"]
```

---

### Step 4.1 — Retriever (Day 1)

**Files to create:**

- `src/qa/__init__.py`
- `src/qa/retriever.py`

**Tasks:**

- [ ] Load embedding model (same as Phase 2)
- [ ] Load all note vectors from `data/embeddings/`
- [ ] `retrieve(query: str, top_k: int = 5) -> list[RetrievedNote]`
- [ ] Rank by cosine similarity
- [ ] Load full note body from wiki path for each hit
- [ ] Return: `{note_id, title, summary, excerpt, score, path}`

**Test:** Query known term from your notes → expected note in top 3.

---

### Step 4.2 — `ask()` RAG function (Day 1–2)

**Files to create:**

- `src/qa/ask.py`

**Tasks:**

- [ ] `ask(question: str, top_k: int = 5) -> AskResult`
- [ ] Steps: retrieve → format context → Groq synthesize → return answer + sources
- [ ] Context formatter: truncate to ~4000 tokens, include titles
- [ ] System prompt rules:
  - Answer ONLY from provided notes
  - Cite note titles
  - Say "I don't have enough in your notes" if retrieval is weak (all scores < 0.3)
- [ ] Return structured `AskResult(answer: str, sources: list[RetrievedNote])`

**Test:** `tests/test_ask.py` with mocked LLM; manual test with 5 real questions.

---

### Step 4.3 — Streamlit app shell (Day 2–3)

**Files to create:**

- `app/app.py`
- `app/components/ask_panel.py`
- `app/components/capture_form.py` (optional)
- `.streamlit/config.toml`

**Layout:**

```
┌──────────────────────────────────────────────────┐
│  SecondSelf — Your Personal AI Second Brain      │
├─────────────────────┬────────────────────────────┤
│  Knowledge Graph    │  Ask Your Brain            │
│  (graph_view)       │  [text input] [Ask button] │
│                     │  Answer markdown           │
│                     │  Source notes expander     │
├─────────────────────┴────────────────────────────┤
│  Sidebar: stats | Process new | Rebuild graph    │
└──────────────────────────────────────────────────┘
```

**Tasks:**

- [ ] `@st.cache_resource` for embedding model + Groq client
- [ ] Ask panel: input → `ask()` → render answer + source list
- [ ] Sidebar stats: note count, link count from `graph.json`
- [ ] Button: "Process new captures" → runs organize pipeline
- [ ] Button: "Rebuild graph" → runs graph export

**Run locally:**

```bash
streamlit run app/app.py
```

---

### Step 4.4 — Integrate graph component (Day 3)

**Files to update:**

- `app/components/graph_view.py`

**Tasks:**

- [ ] Read `data/graph.json` at render time
- [ ] Pass JSON into vis-network HTML template
- [ ] Match height (~500–600px), enable hover tooltips
- [ ] Two-column layout with ask panel

---

### Step 4.5 — End-to-end local test (Day 4)

**Full pipeline test:**

1. Capture new note via CLI
2. Click "Process new captures" in Streamlit
3. Click "Rebuild graph" — new node appears
4. Ask a question about the new note — answer cites it

**Tasks:**

- [ ] Complete E2E flow works locally
- [ ] Update `requirements.txt` with `streamlit>=1.35.0`
- [ ] Update `README.md` with setup, env vars, run, and deploy instructions
- [ ] Prepare demo data: commit subset of `wiki/`, `data/graph.json`, embeddings (or script to rebuild)

---

### Step 4.6 — Deploy to public URL (Day 4–5)

**Platform:** Streamlit Community Cloud (primary) or Hugging Face Spaces (alternative)

**Deploy steps:**

| Step | Action |
|------|--------|
| 1 | Push repo to GitHub |
| 2 | Go to [share.streamlit.io](https://share.streamlit.io) → New app |
| 3 | Main file: `app/app.py` |
| 4 | Python 3.11 |
| 5 | Add Secrets: `GROQ_API_KEY = "gsk_..."` |
| 6 | Deploy → copy public URL |

**`.streamlit/secrets.toml` (local only, for dev):**

```toml
GROQ_API_KEY = "your-key-here"
```

**Cold start mitigation:**

- [ ] Cache embedding model with `@st.cache_resource`
- [ ] Pre-build `data/graph.json` and commit (avoid rebuild on every cold start)
- [ ] Show loading spinner while model loads

---

### Phase 4 acceptance checklist

- [ ] `ask()` returns answers synthesized from your own notes (retrieval + LLM)
- [ ] One Streamlit app contains both the graph and the search bar
- [ ] Deployed live with a public URL
- [ ] Full pipeline works end to end in the deployed app

**Phase 4 done when:** All four boxes checked + public URL shared.

---

## 7. Cross-Phase Timeline

Suggested day-level plan (adjust to your schedule):

| Day | Phase 1 | Phase 2 | Phase 3 | Phase 4 |
|-----|---------|---------|---------|---------|
| Mon | 1.1–1.2 Config + utils | 2.1–2.2 Config + classifier | 3.1 Parser | 4.1 Retriever |
| Tue | 1.3 Detectors | 2.3 Wiki writer | 3.2 Builder | 4.2 ask() |
| Wed | 1.4–1.5 Storage + CLI | 2.4 Embedder | 3.3 Export JSON | 4.3 Streamlit shell |
| Thu | 1.6 Tests | 2.5 Linker | 3.4 Graph UI | 4.4 Graph integrate |
| Fri | 1.7 Real captures (10+) | 2.6–2.7 Pipeline + batch (15+) | 3.5 Polish + validate | 4.5–4.6 E2E + deploy |

### Dependency graph

```mermaid
flowchart TD
    RAW["raw/ captures"] --> CLASS["classifier"]
    CLASS --> WIKI["wiki/ notes"]
    WIKI --> EMB["embeddings"]
    EMB --> LINK["wikilinks"]
    WIKI --> GRAPH["graph.json"]
    EMB --> RAG["retriever"]
    WIKI --> RAG
    RAG --> ASK["ask()"]
    GRAPH --> UI["Streamlit"]
    ASK --> UI
    UI --> DEPLOY["Public URL"]
```

---

## 8. Risk Register & Mitigations

| Risk | Phase | Impact | Mitigation |
|------|-------|--------|------------|
| Groq rate limits | 2, 4 | Pipeline stalls | Exponential backoff; batch with delays; cache classifications |
| Embedding model slow on deploy | 2, 4 | 15s+ cold start | `@st.cache_resource`; pre-warm on app load |
| Too many/few auto-links | 2 | Noisy or empty graph | Tune `SIMILARITY_THRESHOLD`; cap `MAX_LINKS_PER_NOTE` |
| URL fetch fails | 1 | Empty link captures | Store URL + error in meta; retry manually |
| PDF text extraction poor | 1 | Bad classification | Fallback to filename + first page only |
| Streamlit + vis-network height bugs | 3, 4 | Graph not visible | Fixed iframe height; test in deployed env early |
| Secrets leaked to git | 2+ | Security | `.gitignore` `.env`; use platform secrets only |
| Public deploy exposes private notes | 4 | Privacy | Ship demo subset; redact sensitive captures |

---

## 9. Final Launch Checklist

Before declaring SecondSelf **shipped**:

### Code & data

- [ ] All 4 phase acceptance criteria pass
- [ ] `pytest` green for capture, classifier, linker, graph, ask
- [ ] `README.md` documents install, env, CLI, Streamlit, deploy
- [ ] `.env.example` committed; `.env` gitignored

### Product

- [ ] Public URL loads without errors
- [ ] Graph shows real notes with hover, drag, zoom
- [ ] Ask bar returns cited answers from your notes
- [ ] Capture → organize → graph → ask works in deployed app

### Demo readiness

- [ ] 15+ real notes organized in wiki
- [ ] 3+ meaningful auto-links visible in graph
- [ ] 3 demo questions prepared that showcase RAG quality

---

## Appendix — File creation order (quick reference)

| Order | File | Phase |
|-------|------|-------|
| 1 | `src/config.py` | 1 |
| 2 | `src/utils/{ids,timestamps,text_extract}.py` | 1 |
| 3 | `src/capture/{detectors,storage,capture}.py` | 1 |
| 4 | `src/organize/{classifier,wiki_writer,embedder,linker,pipeline}.py` | 2 |
| 5 | `src/graph/{parser,builder,export}.py` | 3 |
| 6 | `frontend/graph.html` | 3 |
| 7 | `src/qa/{retriever,ask}.py` | 4 |
| 8 | `app/app.py` + `app/components/*.py` | 4 |

---

**Next step:** Start [Phase 1, Step 1.1](#step-11--config--paths-day-1) — create `src/config.py` and folder scaffolding.
