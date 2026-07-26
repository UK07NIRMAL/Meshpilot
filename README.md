# MeshPilot

**Enterprise multi-agent workflow automation platform.** Give it a business goal in plain language; a Planner agent breaks it into subtasks, delegates each one to the right specialist agent, and a Report agent synthesizes everything into one final deliverable.

Give the mesh a goal. Watch six agents get it done.

---

## What this is

MeshPilot is not a chatbot, not a ChatGPT wrapper, not a tutorial CRUD app. It's a full-stack agentic platform built the way a real B2B SaaS product would be: clean architecture on the backend, a genuine multi-agent LangGraph pipeline (not a single model pretending to be several), a proper database schema, human-in-the-loop approvals, background execution with live status updates, structured observability, and a production-oriented deployment setup.

It was built to demonstrate modern AI engineering practice: agentic AI, multi-agent orchestration, tool-calling, shared memory, and the boundary between an agent *reasoning* (LangGraph) and a system *executing* (n8n) — a distinction a lot of "AI agent" demos blur.

## How it works

1. You type a goal: *"Launch a referral program — research what competitors offer, draft the campaign copy, and estimate the budget."*
2. The **Planner** agent decomposes it into 2–6 subtasks, each assigned to a specialist: Research, Marketing, Sales, Finance, Report, or DevOps.
3. Each subtask executes through its specialist agent. Status updates land in Postgres the moment they happen — not all at once at the end — so the UI shows a genuinely live execution timeline.
4. The **Report** agent synthesizes every specialist's output into one final deliverable.
5. If a step needs a human decision, a task blocks on an **Approval** — resolvable either in-app or via a Slack round-trip through n8n.

## Architecture

```
┌─────────────┐      ┌──────────────────┐      ┌─────────────────────────────┐
│  Frontend   │─────▶│   Backend API    │─────▶│  Agent orchestration         │
│  (Next.js)  │      │   (FastAPI)      │      │  (LangGraph)                 │
└─────────────┘      └────────┬─────────┘      │  Planner → specialists →     │
                               │                │  Report                      │
                      ┌────────┴────────┐       └──────────────┬───────────────┘
                      │  Postgres/Redis │                      │
                      └─────────────────┘              ┌───────┴────────┐
                                                         │  Tool adapters  │
                      ┌─────────────────┐               │  Gmail/Drive/   │
                      │      n8n        │◀──────────────│  Calendar/Slack/│
                      │  (execution:    │   webhooks     │  GitHub         │
                      │  scheduling,    │───────────────▶│                 │
                      │  retries,       │                └─────────────────┘
                      │  notifications) │
                      └─────────────────┘
```

**The core design principle: LangGraph reasons, n8n executes.** Agents never call Gmail/Slack/GitHub directly or handle retries/scheduling themselves — that's n8n's job, triggered over a webhook boundary. This keeps agent logic testable in isolation (every agent module has tests that mock the LLM, no API key required) and keeps execution concerns (retry, schedule, notify) out of the reasoning layer.

## Tech stack

| Layer | Choices |
|---|---|
| Frontend | Next.js 15, React 19, TypeScript, Tailwind, React Query, Zustand, react-three-fiber |
| Backend | FastAPI, SQLAlchemy (async), PostgreSQL, Redis, Alembic |
| AI / Agents | LangGraph, LangChain, Gemini or any OpenAI-compatible API |
| Automation | n8n |
| Auth | JWT, Google OAuth |
| Deployment | Docker, Docker Compose, GitHub Actions |

## Folder structure

```
meshpilot/
├── backend/
│   └── app/
│       ├── agents/          # LangGraph graph, Planner, six specialist agents
│       ├── api/v1/routers/  # HTTP layer — thin, delegates to services
│       ├── core/            # config, logging, security, exception handling
│       ├── db/              # async session, Redis client
│       ├── models/          # SQLAlchemy ORM models (10 tables)
│       ├── repositories/    # all direct DB access, one per aggregate
│       ├── schemas/         # Pydantic request/response contracts
│       ├── services/        # business logic — orchestrates repositories
│       ├── memory/          # MemoryStore interface + Postgres implementation
│       └── tools/           # ToolAdapter interface + Gmail/Drive/Calendar/Slack/GitHub
├── frontend/
│   ├── app/                 # Next.js App Router pages
│   ├── components/          # ui/, dashboard/, layout/, three/ (the Mesh scene)
│   ├── hooks/                # one file per resource, wraps React Query
│   └── lib/                  # typed API client, Zustand store
├── n8n/                      # importable example workflows
└── .github/workflows/        # CI
```

## Getting started

```bash
git clone <this repo>
cd meshpilot
cp backend/.env.example backend/.env       # add GEMINI_API_KEY or OPENAI_API_KEY at minimum
cp frontend/.env.local.example frontend/.env.local

docker compose up -d --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.db.seed
```

Then open http://localhost:3000, sign in with `admin@meshpilot.local` / `changeme123` (seeded — change this before anything but local dev), and give the mesh a goal.

Full production deployment notes, security checklist, and CI details are in [`DEPLOYMENT.md`](./DEPLOYMENT.md).

### Running tests

```bash
cd backend && pytest -v
```

The suite mocks the LLM throughout, so it runs without any API key or live database — it verifies agent logic, graph structure, and API contracts, not infrastructure.

## Configuration

Every environment variable is documented in `backend/.env.example` and `frontend/.env.local.example`. At minimum you need one LLM provider key (`GEMINI_API_KEY` or `OPENAI_API_KEY`) for agents to do anything; everything else (Google OAuth, Slack, GitHub, n8n) is optional and degrades gracefully when unset — the backend won't crash without them, those specific features just won't work until configured.

## Features

- **Real multi-agent decomposition** — a Planner agent that actually breaks goals into a task tree, not a single prompt pretending to delegate
- **Live execution** — background task execution with per-step status streamed to Postgres as it happens, not batched at the end
- **Human-in-the-loop approvals** — tasks can block pending a decision, resolvable in-app or via Slack through n8n
- **Structured observability** — a real activity log per run, not just print statements
- **Pluggable tools** — Gmail, Drive, Calendar, Slack, GitHub behind one adapter interface; MCP-ready by design
- **A dashboard that looks like a product**, including a from-scratch 3D signature element (the Mesh itself) built for the brand, not a stock Three.js demo

## Honest limitations

This was built without network access in its build environment, which shaped two things worth knowing before you rely on it:

- **Nothing here has been run live.** Every file has been verified for correct syntax and, on the backend, cross-checked field-by-field against the frontend's API contracts — but no server has actually booted, no test suite has actually executed, and no `npm install` has actually completed. Run it yourself and expect to fix small things.
- **Two specific gaps are flagged in code comments, not hidden**: the Postgres-backed LangGraph checkpointer's exact API wasn't verified against a live install, and Gmail/Drive/Calendar tool adapters need per-user OAuth token storage that doesn't exist yet (they currently take a bare access token).

See the "Future scope" section below for the fuller list.

## Future scope

- Per-user OAuth token storage/refresh so Gmail/Drive/Calendar tools work end-to-end without a manually supplied token
- Vector-DB-backed long-term memory (the `MemoryStore` interface is already designed for this — it's a second implementation, not a rewrite)
- A drag-and-drop visual workflow-authoring canvas (today's "workflow builder" is a live execution *viewer*, not a pre-run designer — see the Milestone 11 note in project history)
- MCP server integration for tools (the `ToolAdapter` interface was designed with this in mind)
- Real-time updates over WebSockets instead of polling
- Multi-tenant workspace roles beyond the current owner-only model

## License

MIT — see [`LICENSE`](./LICENSE).

## Contributing

See [`CONTRIBUTING.md`](./CONTRIBUTING.md).
NOT DONE IF SOMEONE WANTS TO HELP APPRECIATE IT
