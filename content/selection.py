from collections.abc import Iterable
from packages.contracts import Asset, Skill, SKILLS
from content.validation import familiar_token_ratio


def select_assets(
    assets: Iterable[Asset],
    sense_id: str,
    skill: Skill | str,
    *,
    seen_families: Iterable[str] = (),
    allow_demo: bool = False,
    limit: int = 3,
    known_senses: set[str] | None = None,
    prerequisites: set[str] | None = None,
    maintenance_senses: set[str] | None = None,
) -> list[Asset]:
    if limit < 0:
        raise ValueError("negative limit")
    seen = set(seen_families)
    eligible = [
        a
        for a in assets
        if a.sense_id == sense_id
        and a.skill == skill
        and a.status == "published"
        and (allow_demo or not a.demo)
        and a.family_id not in seen
    ]
    if prerequisites is not None:
        eligible = [a for a in eligible if set(a.prerequisite_ids) <= prerequisites]
    if known_senses is not None:
        eligible = [
            a
            for a in eligible
            if familiar_token_ratio(a, known_senses)[0] >= 0.95 or a.provenance.get("scaffolded") == "true"
        ]
    maintain = maintenance_senses or set()
    eligible.sort(key=lambda a: (-len(maintain & set(a.support_sense_ids)), a.family_id, -a.version, a.id))
    result = []
    for asset in eligible:
        if asset.family_id not in seen:
            result.append(asset)
            seen.add(asset.family_id)
        if len(result) == limit:
            break
    return result if limit else []


def eligible(
    assets: Iterable[Asset],
    sense_id: str,
    required_modules: Iterable[Skill | str],
    *,
    allow_demo: bool = False,
) -> bool:
    values = list(assets)
    modules = set(required_modules)
    if not modules or modules - set(SKILLS):
        return False
    # Receptive modules need 3 primary + 2 replacements, all independent families.
    return all(
        len(select_assets(values, sense_id, skill, allow_demo=allow_demo, limit=5))
        >= (5 if skill in (Skill.listening, Skill.reading) else 1)
        for skill in modules
    )


def replacement(
    assets: Iterable[Asset],
    sense_id: str,
    skill: Skill,
    seen_families: Iterable[str],
    replacements_used: int,
    *,
    allow_demo: bool = False,
) -> Asset | None:
    if replacements_used >= 2:
        return None
    choices = select_assets(
        assets, sense_id, skill, seen_families=seen_families, allow_demo=allow_demo, limit=1
    )
    return choices[0] if choices else None


def inventory_report(assets: Iterable[Asset], sense_ids: Iterable[str], *, allow_demo=False) -> dict:
    values = list(assets)
    return {
        sense: {
            skill.value: {
                "families": len(
                    select_assets(values, sense, skill, allow_demo=allow_demo, limit=len(values))
                ),
                "required": 5 if skill in (Skill.listening, Skill.reading) else 1,
            }
            for skill in SKILLS
        }
        for sense in sense_ids
    }
