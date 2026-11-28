from collections.abc import Iterable
from hashlib import sha256
from packages.contracts import Asset, Lexeme, Span
from packages.language_packs.text import normalize_search, validate_span


class Catalog:
    def __init__(self, lexemes: Iterable[Lexeme] = (), assets: Iterable[Asset] = ()):
        self.lexemes = {entry.id: entry.model_copy(deep=True) for entry in lexemes}
        self.assets = {a.id: a.model_copy(deep=True) for a in assets}

    def import_lexemes(self, entries: Iterable[Lexeme]) -> None:
        pending = list(entries)
        if len({e.id for e in pending}) != len(pending):
            raise ValueError("duplicate lexical ID")
        for entry in pending:
            if not entry.provenance.get("source") or not entry.provenance.get("license"):
                raise ValueError("provenance required")
            previous = self.lexemes.get(entry.id)
            if previous and previous.language != entry.language:
                raise ValueError("stable ID cannot change language")
            if previous:
                incoming_senses = {sense.id: sense for sense in entry.senses}
                for sense in previous.senses:
                    if incoming_senses.get(sense.id) != sense:
                        raise ValueError("historical sense semantics require a new ID or explicit migration")
            if len({s.id for s in entry.senses}) != len(entry.senses):
                raise ValueError("duplicate sense ID")
        # IDs belong to source identity, never generated from rank or spelling.
        self.lexemes.update({entry.id: entry.model_copy(deep=True) for entry in pending})

    def search(
        self,
        query: str = "",
        *,
        hsk_edition: str | None = None,
        level: str | None = None,
        dataset: str | None = None,
        max_rank: int | None = None,
        learning_status: str | None = None,
        statuses: dict[str, str] | None = None,
    ) -> list[Lexeme]:
        needle = normalize_search(query)
        matches = []
        for entry in self.lexemes.values():
            haystack = " ".join(
                [
                    entry.form,
                    *entry.alternate_forms,
                    *entry.pronunciations,
                    *(s.meaning for s in entry.senses),
                ]
            )
            if needle not in normalize_search(haystack):
                continue
            if hsk_edition and not any(
                c.framework == "HSK" and c.edition == hsk_edition and (level is None or c.level == level)
                for c in entry.classifications
            ):
                continue
            ranks = [f.rank for f in entry.frequency if dataset is None or f.dataset == dataset]
            if (dataset or max_rank) and not ranks:
                continue
            if max_rank and min(ranks) > max_rank:
                continue
            if learning_status and (statuses or {}).get(entry.id, "unassessed") != learning_status:
                continue
            matches.append(entry.model_copy(deep=True))
        return sorted(
            matches,
            key=lambda e: (
                min((f.rank for f in e.frequency if dataset is None or f.dataset == dataset), default=10**12),
                e.id,
            ),
        )


def resolve_span(asset: Asset, span: Span, lexemes: Iterable[Lexeme]) -> list[dict]:
    validate_span(asset.text, span)
    result = []
    for entry in lexemes:
        if span.text in [entry.form, *entry.alternate_forms]:
            result.extend(
                {"lexeme_id": entry.id, "sense_id": sense.id, "meaning": sense.meaning}
                for sense in entry.senses
            )
    return result


def queue_key(lexeme_id: str | None, sense_id: str | None, *, asset_id: str, span: Span) -> str:
    if sense_id and not lexeme_id:
        raise ValueError("sense requires lexical entry")
    raw = (
        f"{lexeme_id}:{sense_id or 'unresolved-sense'}"
        if lexeme_id
        else f"{asset_id}:{span.start}:{span.end}:{span.text}"
    )
    return sha256(raw.encode()).hexdigest()
