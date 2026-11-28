"""Explicit development seed. Never publishes production content."""

import argparse
from services.api.app.config import Settings
from services.api.app.db import AssetRow, IntroductionRow, LexemeRow, SenseRow, database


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
    for entry in entries:
        persist_lexical_relations(session, entry)
    if any(
        entry.id == "demo-like" and entry.provenance.get("license") == "project-development-only"
        for entry in entries
    ):
        # Dedicated generated example; never reuse any assessed content family.
        import hashlib

        example = "我喜欢这本书，因为它很有意思。"
        if session.get(IntroductionRow, "demo-like-introduction-v1") is None:
            session.add(
                IntroductionRow(
                    id="demo-like-introduction-v1",
                    sense_id="demo-like-sense",
                    version=1,
                    example=example,
                    checksum=hashlib.sha256(example.encode()).hexdigest(),
                    status="published",
                    demo=True,
                    provenance={
                        "source": "original generated development introduction,2026-11-04",
                        "license": "project-development-only",
                        "human_review": "not-reviewed",
                        "family_id": "demo-introduction-like-v1",
                    },
                )
            )
            session.flush()
    if any(entry.id == "structural-tone" and entry.language == "x-structural" for entry in entries):
        import hashlib

        example = "STRUCTURAL INTRODUCTION — NOT MANDARIN: fixture-token is an opaque test label."
        if session.get(IntroductionRow, "structural-introduction-v1") is None:
            session.add(
                IntroductionRow(
                    id="structural-introduction-v1",
                    sense_id="structural-tone-sense",
                    version=1,
                    example=example,
                    checksum=hashlib.sha256(example.encode()).hexdigest(),
                    status="published",
                    demo=True,
                    provenance={
                        "source": "authored synthetic software test fixture",
                        "license": "project-development-only",
                        "human_review": "not-applicable-software-fixture",
                    },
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
        if settings.structural_audio:
            from content.testing import load_structural_fixture

            import_catalog(
                session,
                *load_structural_fixture(environment=settings.environment, enabled=settings.structural_audio),
            )


def persist_lexical_relations(session, entry):
    """Index stable lexical relationships separately from the immutable transport snapshot."""
    from services.api.app.db import (
        UsagePatternRow,
        LexicalFormRow,
        PronunciationRow,
        FrequencyDatasetRow,
        FrequencyEntryRow,
        ClassificationRow,
    )

    session.flush()
    for sense in entry.senses:
        for pattern in sense.usage_patterns:
            existing = session.get(UsagePatternRow, pattern)
            if existing and existing.sense_id != sense.id:
                raise ValueError("usage pattern identity changed sense")
            if existing is None:
                session.add(UsagePatternRow(id=pattern, sense_id=sense.id))
    for form in {entry.form, *entry.alternate_forms}:
        row = session.get(LexicalFormRow, (entry.id, form))
        if row is None:
            session.add(LexicalFormRow(lexeme_id=entry.id, form=form, canonical=form == entry.form))
        else:
            row.canonical = form == entry.form
    for value in entry.pronunciations:
        if session.get(PronunciationRow, (entry.id, value)) is None:
            session.add(PronunciationRow(lexeme_id=entry.id, pronunciation=value))
    for frequency in entry.frequency:
        dataset_id = f"{frequency.dataset}:{frequency.version}"
        dataset = session.get(FrequencyDatasetRow, dataset_id)
        if dataset is None:
            session.add(
                FrequencyDatasetRow(
                    id=dataset_id,
                    name=frequency.dataset,
                    version=frequency.version,
                    license=frequency.license,
                    source=frequency.source,
                )
            )
            session.flush()
        elif (dataset.license, dataset.source) != (frequency.license, frequency.source):
            raise ValueError("dataset version provenance conflict")
        row = session.get(FrequencyEntryRow, (dataset_id, entry.id))
        if row is None:
            session.add(FrequencyEntryRow(dataset_id=dataset_id, lexeme_id=entry.id, rank=frequency.rank))
        else:
            row.rank = frequency.rank
    for classification in entry.classifications:
        key = (entry.id, classification.framework, classification.edition)
        row = session.get(ClassificationRow, key)
        if row is None:
            session.add(ClassificationRow(lexeme_id=entry.id, **classification.model_dump()))
        else:
            row.level = classification.level
            row.source = classification.source
    session.flush()


if __name__ == "__main__":
    main()
