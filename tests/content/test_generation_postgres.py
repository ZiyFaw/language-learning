"""Database-backed generation recovery; skipped only when a real PostgreSQL DSN is absent."""

import os
from datetime import timedelta
from pathlib import Path
from uuid import uuid4
import pytest
from sqlalchemy import create_engine, text, select
from sqlalchemy.engine import make_url


@pytest.fixture
def generation_database():
    url = os.getenv("SYSTEM_DATABASE_URL") or os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("real PostgreSQL URL required for generation lease checks")
    if not make_url(url).drivername.startswith("postgresql"):
        pytest.fail("generation lease verification requires PostgreSQL")
    from alembic import command
    from alembic.config import Config
    from services.api.app.db import database
    from services.api.app.seed import import_catalog
    from content.demo import load_demo

    schema = "ll_generation_" + uuid4().hex
    control = create_engine(url)
    with control.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    isolated = (
        make_url(url)
        .update_query_dict({"options": f"-csearch_path={schema}"})
        .render_as_string(hide_password=False)
    )
    # Resolve migration source from actual imported backend, not this test's worktree.
    import services.api.app.db as dbmodule

    api_root = Path(dbmodule.__file__).resolve().parents[1]
    config = Config(str(api_root / "alembic.ini"))
    config.set_main_option("script_location", str(api_root / "migrations"))
    config.set_main_option("sqlalchemy.url", isolated.replace("%", "%%"))
    engine = None
    try:
        command.upgrade(config, "head")
        engine, sessions = database(isolated)
        with sessions.begin() as session:
            import_catalog(session, *load_demo())
        yield sessions
    finally:
        if engine is not None:
            engine.dispose()
        with control.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        control.dispose()


def test_generation_approval_lease_recovery_and_one_draft(generation_database):
    from content.demo import load_demo
    from content.jobs import GenerationWorker
    from services.api.app.content_jobs import ContentJobStore
    from services.api.app.db import ContentGenerationJobRow, AssetRow, now

    sessions = generation_database
    _, assets = load_demo()
    candidate = assets[5].model_copy(update={"id": "generated-candidate", "status": "draft"})
    from content.validation import asset_checksum

    candidate.checksum = asset_checksum(candidate)
    brief = {
        "id": "brief",
        "version": 1,
        "sense_id": candidate.sense_id,
        "usage_pattern_id": candidate.usage_pattern_id,
        "skill": candidate.skill,
        "scenario": "structural",
        "allowed_lexeme_ids": ["demo-like"],
        "prerequisite_ids": [],
        "max_characters": 100,
        "approved_job_id": "job",
        "source_license": "project-development-only",
    }
    with sessions.begin() as session:
        session.add(ContentGenerationJobRow(id="job", actor_id="editor", brief=brief))
    store = ContentJobStore(sessions)
    assert store.claim("worker") is None
    with sessions.begin() as session:
        job = session.get(ContentGenerationJobRow, "job")
        job.approved_by = "publisher"
        job.state = "queued"
    first = store.claim("worker-a")
    assert first is not None and store.claim("worker-b") is None
    with sessions.begin() as session:
        session.get(ContentGenerationJobRow, "job").lease_until = now() - timedelta(seconds=1)
    second = store.claim("worker-b")
    assert second["lease_token"] != first["lease_token"]
    store.complete("job", first["lease_token"], candidate.model_dump(mode="json"), [])
    with sessions() as session:
        assert session.get(AssetRow, "generated-candidate") is None
    # Release second claim through a retriable failure, then run normal processor.
    store.retry("job", second["lease_token"], "provider_unavailable")
    with sessions.begin() as session:
        session.get(ContentGenerationJobRow, "job").next_attempt_at = now() - timedelta(seconds=1)

    class Provider:
        def generate(self, brief):
            return candidate.model_dump(mode="json")

    assert GenerationWorker(store, Provider()).run_once("worker-c")
    assert not GenerationWorker(store, Provider()).run_once("worker-c")
    with sessions() as session:
        job = session.get(ContentGenerationJobRow, "job")
        assert job.state == "needs_review" and job.result_asset_id == "generated-candidate"
        assert session.get(AssetRow, "generated-candidate").status == "draft"
        assert len(list(session.scalars(select(AssetRow).where(AssetRow.id == "generated-candidate")))) == 1
