# Roadmap — Mendeley Invoice Pipeline

Quick-glance phase tracker. Full detail, decisions, and status live in `CLAUDE.md`.

**Build strategy:** vertical slice first — push a few invoices end-to-end (thin),
then scale & harden. Foundational layers (infra/config) are done fully; feature
layers go thin-first.

| | Phase | What it involves |
|---|---|---|
| ✅ | **0 — Foundations & scaffolding** | `src/` layout, `pyproject.toml` + editable install, `.gitignore`/`.gitattributes`, `pydantic-settings` config, git. |
| ✅ | **1 — Azure provisioning** | Connect to existing Document Intelligence + AI Search; endpoints/keys into `.env`; config required. |
| ✅ | **2 — Single-invoice extraction** | Parse one PDF via `prebuilt-invoice`; map output to Pydantic `Invoice`/`LineItem`. |
| 🔨 | **3 — SQL storage** *(current)* | Local Postgres; SQLAlchemy tables mirroring `Invoice`; persist + read back one invoice. |
| ⬜ | **4 — Vector index (pgvector, local)** | ~~Azure AI Search~~ dropped. Local embeddings (fastembed) into pgvector in Postgres; semantic query. |
| ⬜ | **5 — Batch ingestion (1,000)** | Concurrency, throttling/backoff, retries, logging, progress over the full dataset. |
| ⬜ | **6 — Agent (LangGraph)** | Router graph: intent routing → SQL tool / Search tool → answer synthesis. |
| ⬜ | **7 — FastAPI service** | Async endpoints, Pydantic request/response, client lifespan, health checks. |
| ⬜ | **8 — Dockerization** | Multi-stage `Dockerfile`, `.dockerignore`, `docker-compose` (separate `db` + `api`). |
| ⬜ | **9 — Testing & polish** | Unit/integration tests, agent eval, README. |

Legend: ✅ done · 🔨 in progress · ⬜ pending
