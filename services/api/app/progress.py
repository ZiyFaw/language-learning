"""Coverage counts retain sense, skill scope and dataset/framework edition."""

from collections import defaultdict
from sqlalchemy import select
from packages.contracts import SKILLS
from packages.learning import LearningState, entry_mastered, coverage_by_band, sense_coverage
from services.api.app.db import ExposureRow
from services.api.app.service import lexemes


def coverage_summary(session, actor, preferences, rows):
    entries = lexemes(session)
    states = [LearningState.model_validate(row.state) for row in rows]
    selected = {
        entry.id
        for entry in entries
        if entry_mastered(
            [sense.id for sense in entry.senses if sense.common],
            states,
            enabled_modules=preferences.enabled_modules,
        )
    }
    all_four = {
        entry.id
        for entry in entries
        if entry_mastered([sense.id for sense in entry.senses if sense.common], states)
    }
    datasets = defaultdict(dict)
    editions = defaultdict(lambda: defaultdict(set))
    for entry in entries:
        for frequency in entry.frequency:
            datasets[(frequency.dataset, frequency.version)][entry.id] = frequency.rank
        for mapping in entry.classifications:
            if mapping.framework == "HSK":
                editions[mapping.edition][mapping.level or "not_listed"].add(entry.id)
    frequency = []
    for (dataset, version), ranks in sorted(datasets.items()):
        bands = tuple(sorted({3000, 5000, 10000, preferences.goal_frequency}))
        frequency.append(
            {
                "dataset": dataset,
                "version": version,
                "selected_skills": [s.value for s in preferences.enabled_modules],
                "selected_skill_coverage": coverage_by_band(selected, ranks, bands),
                "all_four_skill_coverage": coverage_by_band(all_four, ranks, bands),
                "catalog_entries": len(ranks),
                "goal": preferences.goal_frequency,
                "denominator": "entries in imported dataset version, not requested catalog size",
            }
        )
    hsk = [
        {
            "edition": edition,
            "selected_skills": [s.value for s in preferences.enabled_modules],
            "levels": {
                level: {
                    "catalog_entries": len(ids),
                    "selected_skills_mastered": len(ids & selected),
                    "all_four_mastered": len(ids & all_four),
                }
                for level, ids in sorted(levels.items())
            },
        }
        for edition, levels in sorted(editions.items())
    ]
    observations = session.scalars(select(ExposureRow).where(ExposureRow.account_id == actor.id)).all()
    exposed = defaultdict(list)
    for observation in observations:
        exposed[observation.sense_id].append(observation)
    senses = [sense.id for entry in entries for sense in entry.senses]
    exposure = []
    for sense in senses:
        values = exposed[sense]
        consumed = [event for event in values if event.kind in {"consumed", "introduction"}]
        exposure.append(
            {
                "sense_id": sense,
                "served_count": sum(event.kind == "served" for event in values),
                "exposed_count": len(consumed),
                "last_exposed_at": max((event.at for event in consumed), default=None),
                "assessed_count": sum(state.review_count for state in states if state.sense_id == sense),
            }
        )
    return {
        "frequency_coverage": frequency,
        "hsk_coverage": hsk,
        "exposure_coverage": exposure,
        "sense_coverage": [
            sense_coverage(sense, states, preferences.enabled_modules).model_dump(mode="json")
            for sense in senses
        ],
        "selected_mastered_entries": sorted(selected),
        "all_four_mastered_entries": sorted(all_four),
        "selected_skill_scope": [skill.value for skill in preferences.enabled_modules],
        "all_skill_scope": [skill.value for skill in SKILLS],
    }
