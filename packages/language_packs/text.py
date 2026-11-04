from dataclasses import dataclass
from typing import Protocol, Iterable
import unicodedata
from packages.contracts import Lexeme, Span


def utf16_length(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def slice_utf16(text: str, start: int, end: int) -> str:
    """Reject invalid bounds and split surrogate pairs, rather than replace Unicode."""
    if start < 0 or end < start or end > utf16_length(text):
        raise ValueError("invalid UTF-16 bounds")
    try:
        return text.encode("utf-16-le")[start * 2 : end * 2].decode("utf-16-le")
    except UnicodeDecodeError as error:
        raise ValueError("UTF-16 selection splits a surrogate pair") from error


def utf16_span(text: str, start: int, end: int) -> Span:
    if start < 0 or end < start or end > len(text):
        raise ValueError("invalid character bounds")
    return Span(start=utf16_length(text[:start]), end=utf16_length(text[:end]), text=text[start:end])


def validate_span(text: str, span: Span) -> None:
    if slice_utf16(text, span.start, span.end) != span.text:
        raise ValueError("span text differs from immutable text version")


def normalize_search(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c)).strip()


@dataclass(frozen=True)
class Candidate:
    lexeme_id: str
    sense_ids: tuple[str, ...]
    span: Span


class LanguagePack(Protocol):
    language: str
    direction: str

    def candidates(self, text: str, lexemes: Iterable[Lexeme]) -> list[Candidate]: ...


class MandarinPack:
    language = "zh-Hans"
    direction = "ltr"
    version = "mandarin-lexical-v1"

    def candidates(self, text: str, lexemes: Iterable[Lexeme]) -> list[Candidate]:
        """Return overlapping dictionary phrases; users choose ambiguous segmentation."""
        result = []
        for entry in lexemes:
            if not entry.language.startswith("zh"):
                continue
            for form in dict.fromkeys([entry.form, *entry.alternate_forms]):
                if not form:
                    continue
                offset = 0
                while (index := text.find(form, offset)) >= 0:
                    result.append(
                        Candidate(
                            entry.id,
                            tuple(s.id for s in entry.senses),
                            utf16_span(text, index, index + len(form)),
                        )
                    )
                    offset = index + 1
        return sorted(result, key=lambda c: (c.span.start, -c.span.end, c.lexeme_id))


class StructuralRTLReader:
    """Non-curriculum fixture adapter proving direction and morphology are pack concerns."""

    language = "x-rtl-fixture"
    direction = "rtl"
    version = "structural-v1"

    def candidates(self, text: str, lexemes: Iterable[Lexeme]) -> list[Candidate]:
        result = []
        for entry in lexemes:
            for form in [entry.form, *entry.alternate_forms]:
                if form and form in text:
                    i = text.index(form)
                    result.append(
                        Candidate(
                            entry.id, tuple(s.id for s in entry.senses), utf16_span(text, i, i + len(form))
                        )
                    )
        return result
