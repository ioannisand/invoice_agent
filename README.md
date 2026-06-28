# Mendeley Invoice Pipeline

End-to-end processing pipeline and agentic API over 1,000 auto-generated invoice PDFs.
Parses PDFs with Azure Document Intelligence, stores structured data in SQL and
text/vectors in Azure AI Search, and serves a LangGraph router agent via FastAPI.

See [CLAUDE.md](./CLAUDE.md) for the architecture, roadmap, and current status.

## Project layout

```
src/invoices/      # shared, installable core package
  core/            # config (pydantic-settings), logging
  models/          # Pydantic + SQLAlchemy schemas (shared contract)
  db/              # engine, session factory
  clients/         # Azure Document Intelligence + AI Search wrappers
  ingestion/       # batch/CLI entrypoint(s)
  api/             # FastAPI entrypoint
tests/             # tests
```

## Local setup

```bash
# 1. Activate the virtual environment
.venv\Scripts\activate           # Windows PowerShell

# 2. Install the package (editable) with dev tooling
pip install -e ".[dev]"

# 3. Configure secrets
copy .env.example .env           # then fill in values
```

Dependencies are split into optional groups (`db`, `ingestion`, `api`, `agent`)
installed per phase, e.g. `pip install -e ".[db,ingestion]"`.
