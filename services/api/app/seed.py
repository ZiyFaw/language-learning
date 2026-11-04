"""Explicit development seed. Never publishes production content."""

import argparse
from services.api.app.config import Settings
from services.api.app.db import AssetRow, LexemeRow, SenseRow, database


def import_catalog(session, entries, assets):
    for entry in entries:
        existing = session.get(LexemeRow, entry.id)
        if existing is None:
            session.add(
                LexemeRow(
                    id=entry.id,
                    language=entry.language,
                    form=entry.form,
                    attributes=entry.model_dump(mode="json"),
                )
            )
            session.flush()
            for sense in entry.senses:
                session.add(
                    SenseRow(
                        id=sense.id,
                        lexeme_id=entry.id,
                        meaning=sense.meaning,
                        common=sense.common,
                        patterns=sense.usage_patterns,
                    )
                )
    session.flush()
    for asset in assets:
        existing = session.get(AssetRow, asset.id)
        if existing and existing.payload != asset.model_dump(mode="json"):
            raise ValueError("immutable asset ID already imported with different content")
        if existing is None:
            session.add(
                AssetRow(
                    id=asset.id,
                    version=asset.version,
                    family_id=asset.family_id,
                    sense_id=asset.sense_id,
                    skill=asset.skill,
                    status=asset.status,
                    demo=asset.demo,
                    payload=asset.model_dump(mode="json"),
                )
            )
    session.flush()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", required=True)
    parser.parse_args()
    settings = Settings.from_env()
    if settings.environment not in {"development", "test"} or not settings.demo_content:
        raise SystemExit("demo seed requires development/test and DEMO_CONTENT=true")
    from content.demo import load_demo

    _, sessions = database(settings.database_url)
    with sessions.begin() as session:
        import_catalog(session, *load_demo())


if __name__ == "__main__":
    main()
