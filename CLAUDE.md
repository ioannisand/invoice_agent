# CLAUDE.md — Mendeley Invoice Pipeline

> This file is the project's single source of truth and session-continuity anchor.
> At the start of every session, read this file first to understand where we left off.
> Working style and persona are defined in `system prompt.md` (mentor / pair-programmer,
> teach the "why", paced execution, stop and discuss before big steps).

## What we're building

An end-to-end processing pipeline + agentic API over a dataset of 1,000 auto-generated
electronic invoices (PDFs containing visual anomalies).

```
PDFs ──▶ [Document Intelligence] ──▶ structured fields
                                          │
                        ┌─────────────────┴─────────────────┐
                        ▼                                     ▼
                  [SQL: facts/actions]              [AI Search: semantic/vectors]
                        │                                     │
                        └─────────────────┬───────────────────┘
                                          ▼
                              [LangGraph agent: router]
                                          ▼
                              [FastAPI service] ──▶ [Docker]
```

## Tech stack & learning focus

- **FastAPI** — async design + Pydantic validation
- **LangGraph** — node/edge routing agent
- **Azure (CLI + SDK)** — Document Intelligence, AI Search (no Portal GUI)
- **DevOps** — Docker (multi-container) + Git

## Architecture principle: shared core, thin entrypoints

`invoices` is an installable package (`pip install -e .`) using a `src/` layout.
All **shared** code lives in it (models, db, clients, config). Ingestion and the API
are **separate entrypoints** that import the **same** schemas — one definition, no drift.
This lets them become separate containers later while sharing the core.

```
src/invoices/
  core/        # config (pydantic-settings), logging
  models/      # Pydantic + SQLAlchemy schemas (the shared contract)
  db/          # engine, session factory
  clients/     # Azure Document Intelligence + AI Search wrappers
  ingestion/   # batch/CLI entrypoint(s)
  api/         # FastAPI entrypoint
```

## Roadmap (build bottom-up; each phase produces inspectable output)

- **Phase 0 — Foundations & scaffolding** (local): structure, deps, .gitignore,
  secrets boundary (.env/.env.example), pydantic-settings config, git init.  ✅ DONE
- **Phase 1 — Azure provisioning** (CLI/SDK): resource group, Document Intelligence,
  AI Search; pull endpoints/keys into .env. Cost-aware tier choices.  ✅ DONE
- **Phase 2 — Single-invoice extraction**: inspect dataset, run one PDF through the
  `prebuilt-invoice` model, model output into a Pydantic `Invoice` schema.  ✅ DONE
- **Phase 3 — SQL storage**: relational schema (invoices/line_items/vendors), async
  SQLAlchemy, persist parsed invoices. Local Postgres first.  ← CURRENT
- **Phase 4 — Vector index (LOCAL: pgvector)**: ~~Azure AI Search~~ dropped. Local
  embeddings (fastembed/sentence-transformers) into **pgvector** in Postgres; semantic query.
- **Phase 5 — Batch ingestion (1,000)**: concurrency, throttling/backoff, retries,
  logging, progress.
- **Phase 6 — Agent (LangGraph)**: router graph — intent routing, SQL tool, Search
  tool, answer synthesis.
- **Phase 7 — FastAPI service**: async endpoints, Pydantic I/O, client lifespan,
  health checks.
- **Phase 8 — Dockerization**: multi-stage Dockerfile, .dockerignore, docker-compose
  (separate `db` + `api` services).
- **Phase 9 — Testing & polish**: unit/integration tests, agent eval, README.

## Decisions log

- **SQL**: start with **local Postgres**, migrate to **Azure SQL** later (connection-
  string swap, not a re-architecture).
- **Containers**: DB and app run as **separate containers** (stateful vs stateless,
  independent scaling, mirrors managed Azure SQL). Implemented in Phase 8.
- **Ingestion vs API**: **shared installable package + separate entrypoints** (see
  architecture principle above).
- **Dependency mgmt**: `pyproject.toml` + `src/` layout + editable install
  (`pip install -e .`); optional-dependency groups per concern (ingestion/api/agent/dev).
- **Azure: connect, don't create.** Reuse existing resources in `RG_EDL_REGULATIONS`
  (shared **PROD** subscription `BASF_SC_EDLLABS01_PI_PROD`) — provision nothing, delete
  nothing we didn't create.
- **Auth: API keys for now** (stored in `.env`); graduate to **Entra ID**
  (`DefaultAzureCredential`, no stored secrets) before anything real.
- **Search index: namespaced + isolated.** Create our own `invoices-rag` index on the
  shared `srch-regulations`; never touch existing indexes.
- **Dev approach: vertical slice first.** Thin end-to-end on ~3–5 invoices
  (parse→SQL→search→mini-agent→one API route), THEN scale & harden. Feature layers go
  thin-first; foundational layers (infra/config) are completed fully.
- **Azure AI Search: DROPPED** (losing Azure 2026-06-30 noon). Semantic path goes LOCAL:
  **pgvector** in our Postgres (swap compose image to `pgvector/pgvector:pg17`). (Phase 4)
- **Agent LLM: Claude (Anthropic)**, not Azure OpenAI. (Phase 6)
- **Embeddings: local model** (e.g. fastembed / sentence-transformers) — Anthropic has no
  embeddings API and Azure OpenAI is gone. (Phase 4)
- **No Azure after 2026-06-30 noon.** DI parsing done up front; results frozen to
  `exports/invoices.json` (git-tracked) and reloaded at home — no re-parsing.

## Azure resources (reference) — all in RG_EDL_REGULATIONS, public access ON

- **Document Intelligence**: `testingdoc-intelligence` — kind `FormRecognizer`, **F0 (free)**,
  westeurope. Endpoint + key in `.env`. ⚠️ F0 caps ~500 pages/month + low concurrency →
  a real constraint for the Phase 5 batch of 1,000 (fine for small tests).
- **AI Search**: `srch-regulations` — **basic** tier, northeurope.
  Endpoint `https://srch-regulations.search.windows.net`. Admin key in `.env`.
- **Azure OpenAI** (bonus): `cog-openai-regulations` — swedencentral. Candidate for
  Phase 4 embeddings and/or Phase 6 agent LLM.
- **Azure SQL** (bonus): `sqlsvr-regulations` — target for the Phase 3 "move to Azure SQL".
- **Container Registry** (bonus): `acrregulationsaibox` — push target for Phase 8 images.

Known smell to revisit (Phases 7–8): the single `Settings` now *requires* a DI key, but
the API entrypoint doesn't use DI. Split per-entrypoint config when we separate containers.

## Dataset (reference) — Mendeley auto-generated invoices

- 1000 samples **each** of 3 variants (synthetic, Python-generated; products scraped from
  online marketplaces; billing kept minimal to lower fraud-detection signal):
  - **valid** — clean invoices.  ← using these for the slice.
  - **colored IBAN** — background RGB (255,255,240)→(255,255,254); only the Blue channel varies.
  - **char-spaced IBAN** — spacing coefficient 0.001→1 inserted between IBAN characters.
- Anomalies are **purely visual, on the IBAN only**, scaling from human-detectable to nearly
  invisible; the underlying invoice data stays valid.
- Filename encodes anomaly + intensity:
  `invoice_<id>(_charspace_<coef>)(_color_B_<blue>).pdf` — valid = `invoice_<id>.pdf`.
  The suffix is a free evaluation axis ("at what coefficient does DI's IBAN read break?").
- Line-item `Amount` is **GROSS** (tax-incl): net = Amount/(1+TaxRate). Sum(net)=SubTotal,
  sum(gross)=InvoiceTotal. Don't assume `amount == quantity * unit_price`.

## Open questions (resolve at the relevant phase)

1. ~~Embedding via Azure OpenAI~~ → Azure gone. Use a **local** embedding model
   (fastembed / sentence-transformers) into **pgvector**. (Phase 4)
2. ~~Agent LLM~~ → **Claude (Anthropic)**. Resolved.
3. ~~Dataset location~~ → resolved; see "Dataset (reference)" above. Using valid-info PDFs
   for the slice (a few copied into `data/valid/`, gitignored).
4. ~~Python 3.14 viability~~ → **works** (install + config verified). Resolved.

## Current status — where we left off

**Date:** 2026-06-30
**Phase:** 3 ✅ (slice) DONE → MIGRATING off company laptop + Azure (access ends noon)
**Done (Phase 3):** SQLAlchemy ORM (`InvoiceRow`/`LineItemRow`), async engine/session,
Pydantic→ORM mapper (`ingestion/store.py`), local Postgres via docker-compose (+ adminer);
invoice_1 persisted + read back.
**MIGRATION (2026-06-30):** copy ~100+ valid PDFs into `data/valid/` → `batch_parse_export.py`
parses (Azure DI) + stores in Postgres + freezes to `exports/invoices.json` (git-tracked) →
push to GitHub. AT HOME: clone, venv + `pip install -e ".[db]"`, `docker compose up -d`,
`python scripts/load_export.py` (no Azure).
**Next (at home):** Phase 4 with pgvector + local embeddings; Phase 6 agent on Claude.
