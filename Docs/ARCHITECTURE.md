# SecondSelf — System Architecture

> **Companion doc:** [PROBLEM_STATEMENT.md](./PROBLEM_STATEMENT.md)

This document describes the end-to-end architecture for **SecondSelf**: a personal AI second brain that captures knowledge, organizes it automatically, links related ideas, visualizes them as a graph, and answers questions via retrieval-augmented generation (RAG).

---

## 1. Architecture Overview

SecondSelf is a **file-first, pipeline-driven** system. There is no database in v1 — the filesystem (`raw/`, `wiki/`, `data/`) is the source of truth. Python orchestrates capture, classification, embedding, linking, graph export, and Q&A. Streamlit is the unified UI and deployment surface.

```mermaid
flowchart TB
    subgraph Input["Capture Layer (Week 1)"]
        CLI["capture.py CLI"]
        NOTE["Text note"]
        LINK["URL"]
        FILE["File (PDF, etc.)"]
    end

    subgraph Storage["File Storage"]
        RAW["raw/ — immutable captures"]
        WIKI["wiki/ — organized markdown notes"]
        DATA["data/ — embeddings, graph JSON, index"]
    end

    subgraph Processing["Processing Layer (Week 2)"]
        CLASSIFY["classifier.py — Groq LLM + PARA"]
        EMBED["embedder.py — sentence-transformers"]
        LINKER["linker.py — cosine similarity"]
        PIPELINE["organize.py — orchestration"]
    end

    subgraph Intelligence["Intelligence Layer (Week 4)"]
        RETRIEVE["retriever.py — vector search"]
        ASK["ask.py — RAG synthesis"]
    end

    subgraph Visualization["Visualization (Week 3)"]
        GRAPH_BUILD["graph_builder.py"]
        GRAPH_JSON["data/graph.json"]
        VIS["vis-network / Cytoscape.js"]
    end

    subgraph UI["Presentation & Deploy (Week 4)"]
        ST["Streamlit app.py"]
        DEPLOY["Streamlit Cloud / HF Spaces"]
    end

    NOTE --> CLI
    LINK --> CLI
    FILE --> CLI
    CLI --> RAW

    RAW --> PIPELINE
    PIPELINE --> CLASSIFY
    CLASSIFY --> WIKI
    PIPELINE --> EMBED
    EMBED --> DATA
    PIPELINE --> LINKER
    LINKER --> WIKI

    WIKI --> GRAPH_BUILD
    GRAPH_BUILD --> GRAPH_JSON
    GRAPH_JSON --> VIS
    VIS --> ST

    DATA --> RETRIEVE
    WIKI --> RETRIEVE
    RETRIEVE --> ASK
    ASK --> ST

    ST --> DEPLOY
```

### Design Principles

| Principle | Rationale |
|-----------|-----------|
| **Filesystem as database** | Simple, inspectable, git-friendly; no ops overhead for a solo project |
| **Immutable raw captures** | `raw/` is append-only audit trail; transformations live in `wiki/` |
| **Markdown as wiki format** | Human-readable, supports `[[wikilinks]]`, works with any editor |
| **Local embeddings, remote LLM** | Embeddings are free/local; LLM calls are batched and cached where possible |
| **Progressive enhancement** | Each week adds a layer without breaking prior weeks |
| **Single deployable app** | Streamlit bundles graph + Q&A + capture in one public URL |

---

## 2. Recommended Project Structure

```
secondself/
├── PROBLEM_STATEMENT.md
├── ARCHITECTURE.md
├── README.md
├── requirements.txt
├── .env.example                 # GROQ_API_KEY, etc.
├── .gitignore
│
├── raw/                         # Week 1 — immutable captures
│   └── {timestamp}_{uuid}.{ext}
│
├── wiki/                        # Week 2 — organized notes (PARA subdirs)
│   ├── Projects/
│   ├── Areas/
│   ├── Resources/
│   └── Archives/
│
├── data/                        # Derived artifacts (regenerable)
│   ├── embeddings/
│   │   └── {note_id}.npy        # or single embeddings.pkl / .json
│   ├── graph.json               # Week 3 — nodes + edges
│   └── index.json               # note_id → metadata map
│
├── src/
│   ├── __init__.py
│   ├── config.py                # paths, thresholds, model names
│   │
│   ├── capture/                 # Week 1 — The Archivist
│   │   ├── __init__.py
│   │   ├── capture.py           # CLI entry point
│   │   ├── detectors.py         # note vs URL vs file
│   │   └── storage.py           # write raw/ with id + timestamp
│   │
│   ├── organize/                # Week 2 — The Librarian
│   │   ├── __init__.py
│   │   ├── classifier.py        # LLM → PARA + tags + summary
│   │   ├── embedder.py          # sentence-transformers
│   │   ├── linker.py            # similarity → wikilinks
│   │   ├── wiki_writer.py       # raw → markdown in wiki/
│   │   └── pipeline.py          # organize all unprocessed raw items
│   │
│   ├── graph/                   # Week 3 — The Cartographer
│   │   ├── __init__.py
│   │   ├── parser.py            # read wiki markdown + extract links
│   │   ├── builder.py           # nodes + edges in memory
│   │   └── export.py            # write data/graph.json
│   │
│   ├── qa/                      # Week 4 — The Oracle
│   │   ├── __init__.py
│   │   ├── retriever.py         # embedding search over notes
│   │   └── ask.py               # ask(question) → answer + sources
│   │
│   └── utils/
│       ├── ids.py               # UUID generation
│       ├── timestamps.py
│       └── text_extract.py      # PDF/text extraction helpers
│
├── frontend/                    # Optional: static graph assets
│   └── graph.html               # standalone vis-network page (dev)
│
├── app/
│   ├── app.py                   # Streamlit main entry (Week 4)
│   ├── components/
│   │   ├── graph_view.py        # embed interactive graph
│   │   ├── ask_panel.py         # search bar + answer display
│   │   └── capture_form.py      # optional in-app capture
│   └── assets/
│       └── graph_styles.css
│
├── scripts/
│   ├── organize_all.py          # batch: raw → wiki
│   ├── rebuild_graph.py         # wiki → graph.json
│   └── rebuild_embeddings.py
│
└── tests/
    ├── test_capture.py
    ├── test_classifier.py
    ├── test_linker.py
    ├── test_graph_builder.py
    └── test_ask.py
```

---

## 3. Technology Stack

| Layer | Technology | Why |
|-------|------------|-----|
| Language | Python 3.11+ | Ecosystem for ML, CLI, Streamlit |
| Capture CLI | `argparse` or `typer` | One-command interface |
| LLM (classify + synthesize) | Groq API + Llama 3 | Free tier, fast inference |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`) | Local, free, good enough for notes |
| Similarity | `numpy` / `scikit-learn` cosine similarity | Simple, no vector DB needed at this scale |
| Wiki format | Markdown + YAML frontmatter | Metadata + `[[wikilinks]]` |
| Graph export | JSON (`nodes`, `edges`) | Language-agnostic, easy to render |
| Graph UI | `vis-network` or `Cytoscape.js` via Streamlit `components.html` | Force-directed, hover, drag, zoom |
| Web app | Streamlit | Rapid full-stack UI, free deploy |
| Deploy | Streamlit Community Cloud or Hugging Face Spaces | Public URL, zero server management |
| Secrets | `.env` + platform secrets | `GROQ_API_KEY` never committed |
| Optional | `pypdf` / `pdfplumber` | Extract text from captured PDFs |
| Optional | `requests` + `beautifulsoup4` | Fetch and strip URL content |

---

## 4. Data Models

### 4.1 Raw Capture (`raw/`)

Each capture is a file named:

```
{ISO8601_timestamp}_{short_uuid}.{ext}
```

Example: `2026-07-30T10-15-30_a3f9c2.txt`

**Sidecar metadata** (either embedded header or `{same_name}.meta.json`):

```json
{
  "id": "a3f9c2b1-4e5d-6789-abcd-ef0123456789",
  "timestamp": "2026-07-30T10:15:30Z",
  "type": "note | link | file",
  "source": "cli",
  "original_filename": "research.pdf",
  "content_hash": "sha256:..."
}
```

| Field | Description |
|-------|-------------|
| `id` | UUID v4 — stable identity across pipeline stages |
| `timestamp` | UTC capture time |
| `type` | Detected input kind |
| `content` | Raw body (inline for text; extracted text for PDFs/URLs) |

### 4.2 Wiki Note (`wiki/{PARA}/{slug}.md`)

```markdown
---
id: a3f9c2b1-4e5d-6789-abcd-ef0123456789
raw_id: a3f9c2b1-4e5d-6789-abcd-ef0123456789
para: Resources
tags: [python, rag, embeddings]
summary: "One-line summary from LLM"
created: 2026-07-30T10:15:30Z
links: [other-note-id-1, other-note-id-2]
---

# Note Title

Original or cleaned content here.

## Related
- [[another-note-slug]]
```

**PARA folder mapping:**

| Category | Folder | Meaning |
|----------|--------|---------|
| Projects | `wiki/Projects/` | Active outcomes with deadlines |
| Areas | `wiki/Areas/` | Ongoing responsibilities |
| Resources | `wiki/Resources/` | Reference material |
| Archives | `wiki/Archives/` | Inactive / completed |

### 4.3 Embedding Index (`data/`)

```json
{
  "model": "all-MiniLM-L6-v2",
  "notes": {
    "a3f9c2b1-...": {
      "path": "wiki/Resources/rag-notes.md",
      "vector": [0.012, -0.034, "..."]
    }
  }
}
```

For performance, store vectors in `.npy` or `.pkl` and keep `index.json` as metadata-only.

### 4.4 Graph JSON (`data/graph.json`)

```json
{
  "nodes": [
    {
      "id": "a3f9c2b1-...",
      "label": "RAG Notes",
      "para": "Resources",
      "tags": ["python", "rag"],
      "summary": "One-line summary",
      "path": "wiki/Resources/rag-notes.md"
    }
  ],
  "edges": [
    {
      "source": "a3f9c2b1-...",
      "target": "b7e2d4c0-...",
      "type": "similarity | wikilink",
      "weight": 0.82
    }
  ]
}
```

---

## 5. Component Architecture (by Week)

### Week 1 — Capture Pipeline (The Archivist)

```mermaid
sequenceDiagram
    participant User
    participant CLI as capture.py
    participant Det as detectors.py
    participant Store as storage.py
    participant Raw as raw/

    User->>CLI: python -m src.capture.capture "my idea"
    User->>CLI: python -m src.capture.capture --url https://...
    User->>CLI: python -m src.capture.capture --file doc.pdf

    CLI->>Det: detect input type
    Det-->>CLI: note | link | file
    CLI->>Det: normalize content (fetch URL, extract PDF text)
    CLI->>Store: save(id, timestamp, content, meta)
    Store->>Raw: write file + metadata
    Store-->>User: capture id + path
```

**`capture.py` responsibilities:**

1. Parse CLI args: positional text, `--url`, `--file`
2. Generate `uuid4` + UTC timestamp
3. Normalize content:
   - **Note:** store as `.txt` or `.md`
   - **Link:** fetch page, extract title + main text snippet
   - **File:** copy binary + extract text sidecar if PDF
4. Write to `raw/` — never overwrite existing captures

**CLI examples:**

```bash
python -m src.capture.capture "Remember to review PARA method"
python -m src.capture.capture --url "https://example.com/article"
python -m src.capture.capture --file "./papers/attention.pdf"
```

---

### Week 2 — Organization Pipeline (The Librarian)

```mermaid
flowchart LR
    RAW["raw/ unprocessed"] --> READ["Read content"]
    READ --> LLM["classifier.py<br/>Groq + Llama 3"]
    LLM --> META["PARA + tags + summary"]
    META --> WRITE["wiki_writer.py"]
    WRITE --> WIKI["wiki/{PARA}/{slug}.md"]

    WIKI --> EMB["embedder.py"]
    EMB --> VEC["data/embeddings/"]

    VEC --> LINK["linker.py"]
    WIKI --> LINK
    LINK -->|"similarity ≥ threshold"| WLINK["Insert [[wikilinks]]"]
    WLINK --> WIKI
```

#### 2.1 Classifier (`classifier.py`)

**Input:** raw capture text  
**Output:** structured JSON

```python
@dataclass
class Classification:
    para: Literal["Projects", "Areas", "Resources", "Archives"]
    tags: list[str]
    summary: str
    title: str
```

**LLM prompt pattern (system + user):**

- System: explain PARA framework with examples
- User: provide capture content (truncated to token limit)
- Response: enforce JSON schema via prompt or Groq JSON mode

**Error handling:**

- Retry on rate limit (exponential backoff)
- Fallback: `para=Resources`, empty tags, first-line summary
- Log failures to `data/process_errors.log`

#### 2.2 Embedder (`embedder.py`)

- Model: `sentence-transformers/all-MiniLM-L6-v2` (384-dim, ~80MB)
- Embed: `title + summary + body` concatenation
- Persist per-note vector; rebuild index on batch runs
- Run locally — no API cost

#### 2.3 Linker (`linker.py`)

```python
SIMILARITY_THRESHOLD = 0.75   # tune on real data (0.65–0.85)
MAX_LINKS_PER_NOTE = 5
```

**Algorithm:**

1. Load all existing wiki note embeddings
2. For new note vector `v`, compute cosine similarity against all others
3. For each match where `sim >= threshold` and `note_id != self`:
   - Append `[[target-slug]]` under `## Related` in both notes (bidirectional optional)
   - Record edge in frontmatter `links` array

**Avoid:**

- Linking every note to every note (cap at `MAX_LINKS_PER_NOTE`)
- Re-linking on every run (track `links_computed_at` in frontmatter)

#### 2.4 Pipeline Orchestrator (`pipeline.py`)

```bash
python -m src.organize.pipeline          # process all new raw/
python -m src.organize.pipeline --id UUID  # process one capture
```

Steps per raw item:

1. Skip if `wiki/` note with same `raw_id` exists
2. Classify → write wiki markdown
3. Compute embedding → save to `data/`
4. Find related notes → update wikilinks
5. Mark raw item processed (`.meta.json` flag or move to `raw/processed/`)

---

### Week 3 — Graph Layer (The Cartographer)

```mermaid
flowchart TB
    WIKI["wiki/**/*.md"] --> PARSE["parser.py<br/>frontmatter + [[links]]"]
    PARSE --> NODES["Build nodes"]
    PARSE --> EDGES["Build edges"]
    NODES --> JSON["data/graph.json"]
    EDGES --> JSON
    JSON --> RENDER["vis-network in Streamlit"]
```

#### 3.1 Parser (`parser.py`)

Extract from each markdown file:

- Node fields: `id`, `label` (title), `para`, `tags`, `summary`, `body_preview`
- Edge fields: from `[[wikilinks]]` and frontmatter `links`
- Resolve slugs → note IDs via index

#### 3.2 Builder (`builder.py`)

- Deduplicate edges (undirected: A↔B = one edge)
- Attach `weight` from similarity if available
- Color nodes by PARA category
- Size nodes by link count (optional)

#### 3.3 Interactive Graph (Streamlit integration)

Embed HTML/JS via `streamlit.components.v1.html()`:

| Feature | Implementation |
|---------|----------------|
| Force layout | vis-network `physics: { enabled: true }` |
| Hover popup | `hoverNode` event → show summary + tags |
| Drag + zoom | built-in vis-network interactions |
| Pulse / alive feel | CSS animation on node border or subtle opacity cycle |
| PARA colors | node `color` by category group |

**Rebuild command:**

```bash
python -m src.graph.export   # wiki/ → data/graph.json
```

---

### Week 4 — Q&A + Deployment (The Oracle)

```mermaid
sequenceDiagram
    participant User
    participant ST as Streamlit app
    participant Ask as ask.py
    participant Ret as retriever.py
    participant Emb as embeddings index
    participant Wiki as wiki/
    participant LLM as Groq LLM

    User->>ST: "What do I know about RAG?"
    ST->>Ask: ask(question)
    Ask->>Ret: embed query + top-k search
    Ret->>Emb: cosine similarity
    Emb-->>Ret: top 5 note IDs
    Ret->>Wiki: load note bodies
    Ret-->>Ask: context chunks + sources
    Ask->>LLM: synthesize answer from context only
    LLM-->>Ask: answer text
    Ask-->>ST: { answer, sources[] }
    ST-->>User: rendered answer + citations
```

#### 4.1 Retriever (`retriever.py`)

```python
def retrieve(query: str, top_k: int = 5) -> list[RetrievedNote]:
    ...
```

- Embed query with same model as notes
- Rank by cosine similarity
- Return note path, summary, excerpt, score

#### 4.2 `ask()` (`ask.py`)

```python
def ask(question: str, top_k: int = 5) -> AskResult:
    notes = retrieve(question, top_k)
    context = format_context(notes)   # truncate to LLM window
    answer = llm_synthesize(question, context)
    return AskResult(answer=answer, sources=notes)
```

**RAG prompt rules:**

- Answer ONLY from provided context
- Say "I don't have enough in your notes" if context is empty/irrelevant
- Cite source note titles in the answer
- Include `sources` list in response for UI

#### 4.3 Streamlit App (`app/app.py`)

**Layout:**

```
┌─────────────────────────────────────────────────┐
│  SecondSelf — Your Personal AI Second Brain     │
├──────────────────────┬──────────────────────────┤
│  🧠 Knowledge Graph  │  💬 Ask Your Brain       │
│  (interactive)       │  [ search input ]        │
│                      │  Answer + source notes   │
├──────────────────────┴──────────────────────────┤
│  Optional: Capture form / Rebuild buttons       │
└─────────────────────────────────────────────────┘
```

**Key buttons (sidebar):**

- Rebuild graph
- Process new captures
- Show stats (notes count, links count)

#### 4.4 Deployment Architecture

```mermaid
flowchart LR
    DEV["Local dev"] --> GIT["GitHub repo"]
    GIT --> SC["Streamlit Cloud"]
    SC --> URL["Public URL"]

    subgraph Runtime
        APP["app.py"]
        WIKI2["wiki/ bundled or synced"]
        DATA2["data/ prebuilt"]
        ENV["Secrets: GROQ_API_KEY"]
    end

    SC --> Runtime
```

**Deploy checklist:**

| Item | Detail |
|------|--------|
| Entry point | `app/app.py` |
| Python version | 3.11 in `runtime.txt` or Streamlit config |
| Secrets | `GROQ_API_KEY` in Streamlit Secrets TOML |
| Data | Commit pre-built `wiki/` + `data/graph.json` + embeddings for demo |
| `.streamlit/config.toml` | Theme, server headless settings |
| Cold start | Pre-download embedding model or bake into deploy |

**Note on embeddings at deploy time:**  
`sentence-transformers` model loads on first request (~5–15s). Mitigate by lazy-loading in `@st.cache_resource` or pre-warming on startup.

---

## 6. End-to-End Data Flow

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌──────────────┐
│   CAPTURE   │────▶│  CLASSIFY    │────▶│   EMBED     │────▶│    LINK      │
│  raw/       │     │  PARA+tags   │     │  vectors    │     │  wikilinks   │
└─────────────┘     └──────────────┘     └─────────────┘     └──────────────┘
                                                                    │
                     ┌──────────────┐     ┌─────────────┐          │
                     │   ASK (RAG)  │◀────│  RETRIEVE   │◀─────────┤
                     │  LLM answer  │     │  top-k      │          │
                     └──────────────┘     └─────────────┘          │
                            ▲                                        │
                            │          ┌─────────────┐                 │
                            └──────────│   GRAPH     │◀────────────────┘
                                       │  visualize  │
                                       └─────────────┘
                                              ▲
                                         wiki/ notes
```

**Single happy-path lifecycle:**

1. User captures idea → stored in `raw/`
2. Pipeline classifies → writes `wiki/Resources/my-idea.md`
3. Embedder stores vector → linker adds `[[related-note]]`
4. Graph builder exports updated `graph.json`
5. User opens Streamlit → sees node in graph
6. User asks question → retriever finds notes → LLM answers with citations

---

## 7. Configuration (`src/config.py`)

Centralize magic numbers:

```python
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "raw"
WIKI_DIR = ROOT / "wiki"
DATA_DIR = ROOT / "data"

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
SIMILARITY_THRESHOLD = 0.75
MAX_LINKS_PER_NOTE = 5
RAG_TOP_K = 5
LLM_MODEL = "llama-3.1-8b-instant"   # Groq model id
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
```

---

## 8. Dependencies (`requirements.txt`)

```
# Core
python-dotenv>=1.0.0
typer>=0.12.0                 # or argparse (stdlib)

# Week 2 — LLM + embeddings
groq>=0.9.0
sentence-transformers>=2.7.0
numpy>=1.26.0
scikit-learn>=1.4.0
pyyaml>=6.0.0

# Week 2 — content extraction (optional)
requests>=2.31.0
beautifulsoup4>=4.12.0
pypdf>=4.0.0

# Week 4 — UI + deploy
streamlit>=1.35.0

# Dev
pytest>=8.0.0
```

---

## 9. Security & Privacy Considerations

| Concern | Mitigation |
|---------|------------|
| API key exposure | `.env` locally; platform secrets in prod; never commit keys |
| Public deploy exposes your notes | Use demo subset for public URL, or accept it's a personal brain demo |
| URL fetching SSRF | Allowlist http/https; block localhost/private IPs |
| File upload size | Cap file size in capture (e.g. 10MB) |
| LLM sends note content to Groq | Document this; user opts in by using the app |

---

## 10. Testing Strategy

| Week | What to test | How |
|------|--------------|-----|
| 1 | Capture writes id + timestamp | Unit test + 10+ real manual captures |
| 2 | Classifier returns valid PARA | Mock Groq response + live smoke test |
| 2 | Linker respects threshold | Fixture notes with known similarity |
| 3 | Graph JSON schema | Assert node/edge counts match wiki |
| 4 | `ask()` cites real notes | Ask questions you know answers to |
| 4 | E2E deployed | Public URL: capture → organize → graph → ask |

---

## 11. Week-by-Week Architecture Milestones

| Week | Architecture milestone | Key artifacts |
|------|------------------------|---------------|
| **1** | Ingestion layer complete | `raw/`, `capture.py`, 10+ captures |
| **2** | Knowledge organization layer | `wiki/`, embeddings, auto-links, 15+ notes |
| **3** | Visualization layer | `graph.json`, interactive graph UI |
| **4** | Intelligence + product layer | `ask()`, Streamlit app, public URL |

Each week **extends** the prior architecture — no rewrites. Week 1's `raw/` feeds Week 2's pipeline; Week 2's `wiki/` feeds Week 3's graph and Week 4's RAG.

---

## 12. Future Extensions (Out of Scope for v1)

- SQLite/Chroma vector store for 10k+ notes
- OAuth multi-user support
- Browser extension for one-click capture
- Incremental graph updates via WebSocket
- Obsidian vault import/export
- Background worker queue (Celery/Redis) for async processing

---

## 13. Quick Reference — Module Contracts

| Module | Function | Input | Output |
|--------|----------|-------|--------|
| `capture.py` | `capture()` | text / url / file path | `CaptureResult(id, path)` |
| `classifier.py` | `classify()` | raw text | `Classification` |
| `embedder.py` | `embed()` | text | `np.ndarray` |
| `linker.py` | `find_links()` | note_id, vector | `list[note_id]` |
| `pipeline.py` | `process_raw()` | raw_id | `WikiNote` |
| `builder.py` | `build_graph()` | wiki/ | `Graph(nodes, edges)` |
| `retriever.py` | `retrieve()` | query | `list[RetrievedNote]` |
| `ask.py` | `ask()` | question | `AskResult` |

This architecture satisfies all acceptance criteria in [PROBLEM_STATEMENT.md](./PROBLEM_STATEMENT.md) while staying simple enough to build incrementally over four weeks.
