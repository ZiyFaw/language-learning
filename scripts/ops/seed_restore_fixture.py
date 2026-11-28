"""Add synthetic all-four learning state to a migrated, disposable local PostgreSQL DB.

Run from the repository root before local_restore_drill.py --require-learner-state:
APP_ENV=test AI_PROVIDER=mock DEMO_CONTENT=true DATABASE_URL=<local-fixture-url> \
  python scripts/ops/seed_restore_fixture.py --execute-local-fixture-seed

No migrations, table clears, learner deletion, external AI, or media calls occur.
The fixture remains for the restore drill; quiesce other fixture writers first.
This prepares software recovery evidence, not reviewed Mandarin learning content.
"""

import argparse
import asyncio
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import event, func, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import with_loader_criteria

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

SKILLS = ["listening", "reading", "speaking", "writing"]


class FixtureError(RuntimeError):
    """Only content-free diagnostic messages may be raised as this type."""


def require(condition, message):
    if not condition:
        raise FixtureError(message)


def local_database_url():
    require(
        all(
            os.environ.get(key) == value
            for key, value in {"APP_ENV": "test", "AI_PROVIDER": "mock", "DEMO_CONTENT": "true"}.items()
        ),
        "Set APP_ENV=test, AI_PROVIDER=mock and DEMO_CONTENT=true explicitly",
    )
    value = os.environ.get("DATABASE_URL", "")
    try:
        url = make_url(value)
    except Exception:
        raise FixtureError("Set DATABASE_URL to the disposable local PostgreSQL fixture") from None
    require(
        url.drivername == "postgresql+psycopg"
        and url.host in {"localhost", "127.0.0.1", "::1"}
        and url.database in {"backend_test", "language_learning"}
        and not url.query,
        "Only loopback postgresql+psycopg backend_test/language_learning URLs without query overrides are allowed",
    )
    require(
        not any(os.environ.get(key) for key in ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE")),
        "Unset libpq host-address and service overrides before fixture seeding",
    )
    return value


def seed(url):
    from content.demo import load_demo
    from packages.ai_adapters import AIService
    from packages.ai_adapters.types import AIConfig
    from services.api.app.config import Settings
    from services.api.app.db import (
        Account,
        AssessmentRow,
        AttemptRow,
        CycleRow,
        JobRow,
        OpportunityRow,
        ProgressRow,
        ReviewRow,
        WritingRow,
        database,
    )
    from services.api.app.jobs import DatabaseJobStore
    from services.api.app.main import create_app
    from services.api.app.seed import import_catalog
    from services.workers.writing import WritingWorker

    engine, sessions = database(url)
    fixture_id = uuid4().hex
    subject = "restore-fixture-" + fixture_id
    account_id = hashlib.sha256(subject.encode()).hexdigest()
    ai = AIService(AIConfig(environment="test", provider="mock"))
    settings = Settings(database_url=url, environment="test", auth_mode="development", demo_content=True)
    try:
        with sessions.begin() as session:
            require(
                session.scalar(text("SELECT current_schema()")) == "public", "Public fixture schema required"
            )
            revision = session.scalar(text("SELECT version_num FROM alembic_version"))
            require(bool(revision), "Migrate the fixture database before seeding")
            import_catalog(session, *load_demo())
        app = create_app(settings, engine=engine, ai=ai)

        def only_fixture_jobs(execution):
            if execution.is_select:
                execution.statement = execution.statement.options(
                    with_loader_criteria(JobRow, JobRow.account_id == account_id, include_aliases=True)
                )

        @contextmanager
        def fixture_session():
            # Keep production queue/lease/commit logic, but never claim another account's job.
            with sessions.begin() as session:
                event.listen(session, "do_orm_execute", only_fixture_jobs)
                yield session

        with TestClient(app) as client:

            def request(method, path, body=None):
                headers = {"Authorization": "Bearer dev:" + subject}
                if method != "GET":
                    headers["Idempotency-Key"] = str(uuid4())
                response = client.request(method, path, json=body, headers=headers)
                require(
                    response.status_code == 200,
                    f"Fixture API {method} {path} returned {response.status_code}",
                )
                return response.json()

            preferences = request("GET", "/v1/preferences")
            preferences = request(
                "PATCH",
                "/v1/preferences",
                {
                    "expected_revision": preferences["revision"],
                    "enabled_modules": SKILLS,
                    "ai_consent": True,
                    "microphone_consent": True,
                },
            )
            cycle = request(
                "POST",
                "/v1/cycles",
                {
                    "sense_id": "demo-like-sense",
                    "expected_preference_revision": preferences["revision"],
                },
            )
            require(cycle["required_modules"] == SKILLS, "Fixture cycle must include all four skills")
            for skill in SKILLS[:2]:
                assets = sorted((a for a in cycle["assets"] if a["skill"] == skill), key=lambda a: a["id"])
                require(len(assets) >= 3, "Fixture needs three receptive assets per skill")
                for slot, asset in enumerate(assets[:3]):
                    attempt = request(
                        "POST",
                        "/v1/attempts",
                        {
                            "cycle_id": cycle["id"],
                            "skill": skill,
                            "asset_id": asset["id"],
                            "slot": slot,
                        },
                    )
                    request(
                        "POST",
                        f"/v1/attempts/{attempt['id']}/answers",
                        {
                            "expected_revision": attempt["revision"],
                            "answers": [q["answer"] for q in asset["questions"]],
                        },
                    )
            conversation = request("POST", "/v1/conversations", {"mode": "guided", "cycle_id": cycle["id"]})
            for turn in range(3):
                conversation = request(
                    "POST",
                    f"/v1/conversations/{conversation['id']}/turns",
                    {
                        "expected_revision": conversation["revision"],
                        "opportunity_id": conversation["opportunity_id"],
                        "text": f"喜欢 synthetic restore fixture response {turn}",
                    },
                )
            submission = request(
                "POST",
                "/v1/writing-submissions",
                {
                    "cycle_id": cycle["id"],
                    "text": "我喜欢茶，因为茶很好喝。",
                },
            )
            require(submission["state"] == "pending", "Fixture writing must use the durable queue")
            store = DatabaseJobStore(SimpleNamespace(begin=fixture_session))
            worker = WritingWorker(store, ai, worker_id="restore-fixture-" + fixture_id)
            require(asyncio.run(worker.run_once()), "Fixture writing worker did not claim its job")
            writing = request("GET", f"/v1/writing-submissions/{submission['id']}")
            final = request("GET", f"/v1/cycles/{cycle['id']}")
            require(writing["state"] == "completed", "Fixture writing worker did not complete")
            require(final["state"] == "completed", "Fixture all-four cycle did not complete")
            require(final["result"]["score_scope"] == SKILLS, "Fixture score scope changed")

        rows = {
            Account: 1,
            CycleRow: 1,
            AttemptRow: 6,
            AssessmentRow: 4,
            ReviewRow: 4,
            ProgressRow: 4,
            OpportunityRow: 3,
            WritingRow: 1,
        }
        counts = {}
        with sessions() as session:
            for row, minimum in rows.items():
                owner = row.id if row is Account else row.account_id
                count = session.scalar(select(func.count()).select_from(row).where(owner == account_id))
                counts["public." + row.__tablename__] = count
                require(count >= minimum, "Synthetic learner ledgers lack required all-four state")
            require(
                session.scalar(select(JobRow.state).where(JobRow.account_id == account_id)) == "completed",
                "Fixture durable writing job did not commit",
            )
        return {
            "state": "seeded",
            "scope": "local synthetic all-four restore fixture; mock AI only",
            "fixture_id": fixture_id,
            "cycle_id": cycle["id"],
            "migration_revision": revision,
            "row_counts": counts,
        }
    finally:
        engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-local-fixture-seed", action="store_true", required=True)
    parser.parse_args()
    try:
        report = seed(local_database_url())
    except FixtureError as exc:
        raise SystemExit(str(exc)) from None
    except Exception:
        # Driver/provider exceptions may contain connection details or submitted content.
        raise SystemExit(
            "Fixture seed failed; synthetic partial state may remain; no data was cleared"
        ) from None
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
