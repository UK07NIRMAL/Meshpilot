"""
Checkpointer factory for LangGraph.

A checkpointer is what lets a workflow run pause (e.g. blocked on a
human Approval row) and resume later, possibly in a different process,
without replaying already-completed work. Local dev and tests use an
in-memory checkpointer; anywhere else, state is persisted to Postgres
via `thread_id = workflow_run_id`, so `GET /workflows/{id}` can be
answered even if the process that started the run has since restarted.

CAVEAT: `langgraph-checkpoint-postgres`'s public API has shifted
across LangGraph releases and this module could not be executed
against a live install in this environment (no network access at
build time). Before depending on this in a real deployment: pin
`langgraph-checkpoint-postgres` to a version compatible with the
`langgraph` version actually installed, and confirm
`AsyncPostgresSaver.setup()` runs cleanly against your database.
"""

from langgraph.checkpoint.memory import MemorySaver

from app.config import get_settings

_postgres_checkpointer = None


async def get_checkpointer():
    settings = get_settings()

    if settings.ENVIRONMENT == "local":
        # Deterministic, zero-dependency default — fine for local dev and
        # unit tests, where a run doesn't need to survive a process restart.
        return MemorySaver()

    global _postgres_checkpointer
    if _postgres_checkpointer is not None:
        return _postgres_checkpointer

    try:
        from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
    except ImportError as exc:
        raise RuntimeError(
            "langgraph-checkpoint-postgres is required outside local dev "
            "(see the caveat in app/agents/graph/checkpointer.py). Install it, "
            "confirm its API against the installed langgraph version, and retry."
        ) from exc

    conn_string = str(settings.DATABASE_URL).replace("postgresql+asyncpg", "postgresql")
    saver = AsyncPostgresSaver.from_conn_string(conn_string)
    await saver.setup()
    _postgres_checkpointer = saver
    return _postgres_checkpointer
