"""Upgrade populated historical PostgreSQL schemas, not just empty databases."""

import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import MetaData, Table, create_engine, select, text
from sqlalchemy.engine import make_url


def test_upgrade_populated_0001_to_head():
    url = os.getenv("SYSTEM_DATABASE_URL") or os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("SYSTEM_DATABASE_URL or TEST_DATABASE_URL is required for PostgreSQL migration testing")
    parsed = make_url(url)
    if not parsed.drivername.startswith("postgresql"):
        pytest.fail("Migration testing requires PostgreSQL")

    root = Path(__file__).resolve().parents[2]
    schema = "ll_upgrade_" + uuid4().hex
    control = create_engine(parsed)
    isolated = None
    created = False
    try:
        with control.begin() as connection:
            connection.execute(text(f'CREATE SCHEMA "{schema}"'))
        created = True
        isolated_url = parsed.update_query_dict({"options": f"-csearch_path={schema}"})
        isolated = create_engine(isolated_url)
        config = Config(str(root / "services/api/alembic.ini"))
        config.set_main_option("script_location", str(root / "services/api/migrations"))
        config.set_main_option(
            "sqlalchemy.url", isolated_url.render_as_string(hide_password=False).replace("%", "%%")
        )
        assert ScriptDirectory.from_config(config).get_heads() == ["0008"]
        command.upgrade(config, "0001")
        metadata = MetaData()

        def table(name):
            return Table(name, metadata, autoload_with=isolated)

        created_at = datetime(2025, 1, 2, 12, tzinfo=timezone.utc)
        preferences = {"enabled_modules": ["reading", "writing"], "ai_consent": True}
        questions = [{"prompt": "Which?", "choices": ["A", "B"], "answer": 1}]
        attributes = {
            "form": "喜欢",
            "alternate_forms": ["喜歡"],
            "pronunciations": ["xǐhuān"],
            "senses": [{"id": "sense-1", "usage_patterns": ["pattern-1"]}],
            "frequency": [
                {"dataset": "sample", "version": "v1", "rank": 7, "license": "fixture", "source": "fixture"}
            ],
            "classifications": [{"framework": "HSK", "edition": "2021", "level": "2", "source": "fixture"}],
        }
        with isolated.begin() as connection:
            connection.execute(
                table("accounts").insert(),
                dict(id="learner", subject="subject", created_at=created_at, deleted=False),
            )
            connection.execute(
                table("profiles").insert(),
                dict(account_id="learner", language="zh-Hans", revision=4, preferences=preferences),
            )
            connection.execute(
                table("lexemes").insert(),
                dict(id="lexeme-1", language="zh-Hans", form="喜欢", attributes=attributes),
            )
            connection.execute(
                table("senses").insert(),
                dict(
                    id="sense-1", lexeme_id="lexeme-1", meaning="to like", common=True, patterns=["pattern-1"]
                ),
            )
            connection.execute(
                table("assets").insert(),
                dict(
                    id="asset-1",
                    version=1,
                    family_id="family-1",
                    sense_id="sense-1",
                    skill="reading",
                    status="published",
                    demo=True,
                    revision=0,
                    payload={"questions": questions},
                ),
            )
            connection.execute(
                table("cycles").insert(),
                dict(
                    id="cycle-1",
                    account_id="learner",
                    sense_id="sense-1",
                    language="zh-Hans",
                    preference_revision=4,
                    required_modules=["reading", "writing"],
                    policy_version="1.1.0",
                    revision=1,
                    state="active",
                    result=None,
                    created_at=created_at,
                ),
            )
            connection.execute(
                table("attempts").insert(),
                dict(
                    id="attempt-1",
                    account_id="learner",
                    cycle_id="cycle-1",
                    asset_id="asset-1",
                    skill="reading",
                    slot=0,
                    revision=2,
                    state="completed",
                    assisted=False,
                    canonical=True,
                    answers=[1],
                    numerator=1,
                    created_at=created_at,
                ),
            )
            connection.execute(
                table("conversations").insert(),
                dict(
                    id="conversation-1",
                    account_id="learner",
                    cycle_id="cycle-1",
                    state={"mode": "guided"},
                    created_at=created_at,
                ),
            )
        command.upgrade(config, "0004")
        metadata.clear()
        with isolated.begin() as connection:
            connection.execute(
                table("vocabulary_queue").insert(),
                dict(
                    id="queue-1",
                    account_id="learner",
                    dedup_key="conversation:1",
                    lexeme_id=None,
                    sense_id=None,
                    asset_id=None,
                    conversation_id="conversation-1",
                    span={"text": "喜欢", "start": 0, "end": 2},
                    state="queued",
                ),
            )
        command.upgrade(config, "head")
        command.upgrade(config, "head")
        metadata.clear()
        with isolated.connect() as connection:

            def one(name):
                return connection.execute(select(table(name))).mappings().one()

            assert connection.execute(text("SELECT version_num FROM alembic_version")).scalars().all() == [
                "0008"
            ]
            account = one("accounts")
            assert account["subject"] == "subject" and account["deletion_state"] == "none"
            assert one("profiles")["preferences"] == preferences
            snapshot = one("preference_snapshots")
            assert snapshot["revision"] == 4 and snapshot["preferences"] == preferences
            assert one("lexemes")["attributes"] == attributes
            assert {
                (row.form, row.canonical) for row in connection.execute(select(table("lexical_forms")))
            } == {("喜欢", True), ("喜歡", False)}
            assert one("pronunciations")["pronunciation"] == "xǐhuān"
            assert one("usage_patterns")["sense_id"] == "sense-1"
            assert one("frequency_entries")["rank"] == 7
            assert one("classification_mappings")["level"] == "2"
            assert one("cycles")["required_modules"] == ["reading", "writing"]
            attempt = one("attempts")
            assert attempt["answers"] == [1] and attempt["questions"] == questions
            assert (attempt["question_language"], attempt["replay_count"], attempt["playback_speed"]) == (
                "en",
                0,
                1.0,
            )
            queue = one("vocabulary_queue")
            assert queue["span"]["text"] == "喜欢" and queue["source_at"] == created_at
    finally:
        if isolated is not None:
            isolated.dispose()
        if created:
            with control.begin() as connection:
                connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        control.dispose()
