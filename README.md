# SecondSelf — Your Personal AI Second Brain

Capture anything, let AI organize it, visualize it as a knowledge graph, and ask questions over your own notes.

> **Status:** Phase 0 complete — project scaffolding ready. Phase 1 (capture pipeline) coming next.

## Docs

| Document | Description |
|----------|-------------|
| [PHASE_0.md](./Docs/PHASE_0.md) | Completed prerequisites & scaffolding |
| [PROBLEM_STATEMENT.md](./Docs/PROBLEM_STATEMENT.md) | What we're building (4-week plan) |
| [ARCHITECTURE.md](./Docs/ARCHITECTURE.md) | System design & data models |
| [IMPLEMENTATION_PLAN.md](./Docs/IMPLEMENTATION_PLAN.md) | Phase-by-phase build guide |
| [edge-case.md](./Docs/edge-case.md) | Edge cases & failure modes |

## Prerequisites

- Python 3.11+
- Git

## Setup

```bash
# Clone and enter project
cd Masai-loop-w1s1

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (macOS/Linux)
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template (Phase 2+)
copy .env.example .env
```

## Project structure

```
raw/          # Immutable captures (Phase 1)
wiki/         # Organized markdown notes (Phase 2)
  Projects/
  Areas/
  Resources/
  Archives/
data/         # Embeddings, graph JSON, index (Phase 2+)
src/          # Python source
tests/        # Unit tests
scripts/      # Batch utilities
app/          # Streamlit app (Phase 4)
Docs/         # Project documentation
```

## Development phases

| Phase | Codename | Status |
|-------|----------|--------|
| 0 | Prerequisites | Done |
| 1 | The Archivist — capture pipeline | Not started |
| 2 | The Librarian — auto-organize | Not started |
| 3 | The Cartographer — knowledge graph | Not started |
| 4 | The Oracle — RAG + deploy | Not started |

## Capture (Phase 1 — coming soon)

```bash
python -m src.capture.capture "My note text"
python -m src.capture.capture --url "https://example.com"
python -m src.capture.capture --file "./document.pdf"
```

## License

Personal learning project.
