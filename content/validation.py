from hashlib import sha256
import json
from collections.abc import Iterable, Mapping
from packages.contracts import Asset, Lexeme, Skill
from packages.language_packs.text import validate_span


def asset_checksum(asset: Asset) -> str:
    """Digest all instructional payload, excluding mutable publication projection."""
    payload = asset.model_dump(mode="json", exclude={"checksum", "status"})
    return sha256(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def validate_asset(
    asset: Asset,
    lexemes: Iterable[Lexeme] | Mapping[str, Lexeme],
    *,
    available_audio_keys: Iterable[str] = (),
    require_audio: bool = True,
    withdrawn_sense_ids: Iterable[str] = (),
) -> list[str]:
    entries = list(lexemes.values() if isinstance(lexemes, Mapping) else lexemes)
    senses = {s.id: (entry, s) for entry in entries for s in entry.senses}
    ids = {entry.id for entry in entries}
    errors = []
    if asset.sense_id not in senses:
        errors.append("missing_target_sense")
    else:
        entry, sense = senses[asset.sense_id]
        if asset.language != entry.language:
            errors.append("language_mismatch")
        if asset.usage_pattern_id not in sense.usage_patterns:
            errors.append("wrong_usage_pattern")
        if not any(form in asset.text for form in [entry.form, *entry.alternate_forms]):
            errors.append("target_absent")
    for sense_id in [asset.sense_id, *asset.support_sense_ids]:
        if sense_id not in senses:
            errors.append("missing_sense_dependency")
        if sense_id in set(withdrawn_sense_ids):
            errors.append("withdrawn_sense_dependency")
    if not asset.text.strip() or not asset.family_id.strip():
        errors.append("empty_text_or_family")
    if asset.checksum != asset_checksum(asset):
        errors.append("checksum_mismatch")
    for key in ("source", "license", "generator_version"):
        if not asset.provenance.get(key):
            errors.append("missing_provenance_" + key)
    if asset.skill in (Skill.listening, Skill.reading):
        if len(asset.questions) != 3:
            errors.append("requires_three_questions")
        if not any(q.tests_target for q in asset.questions):
            errors.append("missing_target_question")
    if len({q.id for q in asset.questions}) != len(asset.questions):
        errors.append("duplicate_question_id")
    for q in asset.questions:
        if q.answer >= len(q.options):
            errors.append("answer_out_of_range")
        if len(set(q.options)) != len(q.options):
            errors.append("duplicate_answer_options")
        try:
            validate_span(asset.text, q.evidence)
            if not q.evidence.text.strip():
                errors.append("empty_question_evidence")
        except ValueError:
            errors.append("invalid_question_evidence")
    if len({t.id for t in asset.tokens}) != len(asset.tokens):
        errors.append("duplicate_token_id")
    for token in asset.tokens:
        try:
            validate_span(asset.text, token.span)
        except ValueError:
            errors.append("invalid_token_span")
        if set(token.lexeme_ids) - ids or set(token.sense_ids) - senses.keys():
            errors.append("unknown_token_reference")
    if asset.skill == Skill.listening and require_audio:
        if not asset.audio_key or asset.audio_key not in set(available_audio_keys):
            errors.append("audio_missing")
    return sorted(set(errors))


def familiar_token_ratio(asset: Asset, known_senses: set[str]) -> tuple[float, set[str]]:
    tokens = [t for t in asset.tokens if t.sense_ids and asset.sense_id not in t.sense_ids]
    if not tokens:
        return 1.0, set()
    unknown = [t for t in tokens if not set(t.sense_ids) & known_senses]
    return (len(tokens) - len(unknown)) / len(tokens), {t.span.text for t in unknown}
