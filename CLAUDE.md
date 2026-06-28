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
  secrets boundary (.env/.env.example), pydantic-settings config, git init.  ← CURRENT
- **Phase 1 — Azure provisioning** (CLI/SDK): resource group, Document Intelligence,
  AI Search; pull endpoints/keys into .env. Cost-aware tier choices.
- **Phase 2 — Single-invoice extraction**: inspect dataset, run one PDF through the
  `prebuilt-invoice` model, model output into a Pydantic `Invoice` schema.
- **Phase 3 — SQL storage**: relational schema (invoices/line_items/vendors), async
  SQLAlchemy, persist parsed invoices. Local Postgres first.
- **Phase 4 — Vector index (AI Search)**: index schema, chunking + embeddings, push
  docs, test semantic query.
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

## Open questions (resolve at the relevant phase)

1. Embedding model source — Azure OpenAI access? (Phase 4)
2. Agent reasoning LLM — Azure OpenAI vs Anthropic/Claude? (Phase 6)
3. Dataset location — the 1,000 PDFs aren't in the workspace yet. (Phase 2)
4. Python version — venv is **3.14** (bleeding edge); fall back to 3.12 if wheels
   are missing. (Phase 0)

## Current status — where we left off

**Date:** 2026-06-27
**Phase:** 0 (Foundations & scaffolding) — IN PROGRESS
**Done:** Roadmap agreed; scaffolding files created (structure, .gitignore,
.env.example, pyproject.toml, README, package skeleton).
**Next:** Add `pydantic-settings` config layer, run `pip install -e .[dev]`
(verify Python 3.14 works), then `git init` + first commit.
