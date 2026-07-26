# Contributing to MeshPilot

## Getting set up

Follow the "Getting started" section in [`README.md`](./README.md), then:

```bash
# Backend
cd backend
pip install -r requirements.txt
pytest -v                      # should pass with zero configuration — LLM calls are mocked

# Frontend
cd frontend
npm install
npm run lint
npm run dev
```

## Project conventions

- **Backend**: routers stay thin — they call a service, they don't contain business logic. Services orchestrate repositories; repositories are the only place raw SQLAlchemy queries live. Domain errors are `MeshPilotError` subclasses (see `app/core/exceptions.py`), never a bare `HTTPException` from inside a service.
- **Agents**: every agent module should be testable with a mocked LLM — see `tests/test_planner_agent.py` or `tests/test_graph_full_flow.py` for the pattern (monkeypatch `get_chat_model`).
- **Tools**: new integrations implement the `ToolAdapter` interface (`app/tools/base.py`) and register in `app/tools/registry.py`. Never call an external SDK directly from an agent.
- **Frontend**: one hook file per API resource under `hooks/`, wrapping React Query. Components stay presentational where possible; data-fetching logic lives in hooks, not inline in pages.
- **Migrations**: any model change needs a matching Alembic migration. Don't hand-edit the schema without one.

## Before opening a PR

- `pytest -v` passes in `backend/`
- `npm run lint` and `npm run build` pass in `frontend/`
- New endpoints have at least one test covering the error path, not just the happy path
- If you're adding a new agent type or tool adapter, update the relevant section of `README.md`

## Reporting issues

Open an issue with: what you expected, what happened instead, and (for backend issues) the relevant lines from `docker compose logs backend`.
