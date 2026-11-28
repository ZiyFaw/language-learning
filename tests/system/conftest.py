"""Isolated real-PostgreSQL acceptance harness; no SQLite substitute."""

import asyncio
import os
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


@dataclass
class Harness:
    app: object
    client: TestClient
    ai: object
    subject: str

    @property
    def headers(self):
        return {"Authorization": f"Bearer dev:{self.subject}"}

    def request(self, method, path, body=None, *, key=None, expected=200, headers=None):
        values = self.headers | (headers or {})
        if method.upper() not in {"GET", "HEAD"}:
            values["Idempotency-Key"] = key or str(uuid4())
        response = self.client.request(method, path, json=body, headers=values)
        assert response.status_code == expected, (method, path, response.status_code, response.text)
        return response.json()

    def preferences(self, skills, **changes):
        current = self.request("GET", "/v1/preferences")
        return self.request(
            "PATCH",
            "/v1/preferences",
            {
                "expected_revision": current["revision"],
                "enabled_modules": list(skills),
                **changes,
            },
        )

    def cycle(self):
        preferences = self.request("GET", "/v1/preferences")
        return self.request(
            "POST",
            "/v1/cycles",
            {
                "sense_id": "demo-like-sense",
                "expected_preference_revision": preferences["revision"],
            },
        )

    def start_attempt(self, cycle, asset, slot):
        return self.request(
            "POST",
            "/v1/attempts",
            {
                "cycle_id": cycle["id"],
                "skill": asset["skill"],
                "asset_id": asset["id"],
                "slot": slot,
            },
        )

    def answer(self, attempt, asset, *, correct=True, key=None):
        answers = [
            q["answer"] if correct else (q["answer"] + 1) % len(q["options"]) for q in asset["questions"]
        ]
        return self.request(
            "POST",
            f"/v1/attempts/{attempt['id']}/answers",
            {
                "expected_revision": attempt["revision"],
                "answers": answers,
            },
            key=key,
        )

    def receptive(self, cycle, skill, *, correct=True):
        assets = sorted((a for a in cycle["assets"] if a["skill"] == skill), key=lambda a: a["id"])
        for slot, asset in enumerate(assets[:3]):
            self.answer(self.start_attempt(cycle, asset, slot), asset, correct=correct)
        return self.request("GET", f"/v1/cycles/{cycle['id']}")

    def speaking(self, cycle, *, turns=3):
        conversation = self.request(
            "POST",
            "/v1/conversations",
            {
                "mode": "guided",
                "cycle_id": cycle["id"],
            },
        )
        for turn in range(turns):
            conversation = self.request(
                "POST",
                f"/v1/conversations/{conversation['id']}/turns",
                {
                    "expected_revision": conversation["revision"],
                    "opportunity_id": conversation["opportunity_id"],
                    "text": f"喜欢 structural response {turn}",
                },
            )
        if turns < 3:
            conversation = self.request(
                "POST",
                f"/v1/conversations/{conversation['id']}/end",
                {
                    "expected_revision": conversation["revision"],
                },
            )
        return conversation

    def writing(self, cycle):
        from services.api.app.jobs import DatabaseJobStore
        from services.workers.writing import WritingWorker

        submission = self.request(
            "POST",
            "/v1/writing-submissions",
            {
                "cycle_id": cycle["id"],
                "text": "我喜欢茶，因为茶很好喝。",
            },
        )
        assert submission["state"] == "pending"
        worker = WritingWorker(DatabaseJobStore(self.app.state.sessions), self.ai, worker_id="system-qa")
        assert asyncio.run(worker.run_once()) is True
        return self.request("GET", f"/v1/writing-submissions/{submission['id']}")

    def finish(self, cycle):
        for skill in cycle["required_modules"]:
            if skill in ("listening", "reading"):
                self.receptive(cycle, skill)
            elif skill == "speaking":
                self.speaking(cycle)
            else:
                self.writing(cycle)
        return self.request("GET", f"/v1/cycles/{cycle['id']}")


@pytest.fixture(scope="session")
def system_database():
    url = os.environ.get("SYSTEM_DATABASE_URL")
    if not url:
        pytest.skip("SYSTEM_DATABASE_URL is required for real PostgreSQL system acceptance")
    if not make_url(url).drivername.startswith("postgresql"):
        pytest.fail("System acceptance requires PostgreSQL; SQLite cannot establish these guarantees")
    from alembic import command
    from alembic.config import Config
    from content.demo import load_demo
    from services.api.app.db import database
    from services.api.app.seed import import_catalog

    root = Path(__file__).resolve().parents[2]
    schema = "ll_system_" + uuid4().hex
    control = create_engine(url)
    with control.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    isolated_url = make_url(url).update_query_dict({"options": f"-csearch_path={schema}"})
    isolated = isolated_url.render_as_string(hide_password=False)
    engine = None
    try:
        config = Config(str(root / "services/api/alembic.ini"))
        config.set_main_option("script_location", str(root / "services/api/migrations"))
        config.set_main_option("sqlalchemy.url", isolated.replace("%", "%%"))
        command.upgrade(config, "head")
        engine, sessions = database(isolated)
        with sessions.begin() as session:
            import_catalog(session, *load_demo())
        yield isolated, engine
    finally:
        if engine is not None:
            engine.dispose()
        with control.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        control.dispose()


@pytest.fixture
def harness(system_database):
    from packages.ai_adapters.service import AIService
    from packages.ai_adapters.types import AIConfig
    from services.api.app.config import Settings
    from services.api.app.main import create_app

    url, engine = system_database
    ai = AIService(AIConfig(environment="test", provider="mock"))
    app = create_app(
        Settings(database_url=url, environment="test", demo_content=True, admin_subjects=("qa-admin",)),
        engine=engine,
        ai=ai,
    )
    with TestClient(app) as client:
        yield Harness(app, client, ai, "system-" + uuid4().hex)
