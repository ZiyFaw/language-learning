"""Explicit test-only structural media; never a Mandarin lesson or a production catalog."""

import io
import math
import struct
import wave
from hashlib import sha256
from packages.contracts import Asset, Lexeme, Sense, Frequency, Question, Token, Skill
from packages.language_packs.text import utf16_span
from content.validation import asset_checksum

AUDIO_KEY = "structural-test/tone-v1.wav"
SENSE_ID = "structural-tone-sense"
NOTICE = "STRUCTURAL AUDIO TEST — NOT MANDARIN"


def require_structural_test(environment: str, enabled: bool) -> None:
    if environment != "test" or enabled is not True:
        raise PermissionError("structural media requires APP_ENV=test and ENABLE_STRUCTURAL_AUDIO=true")


def structural_tone_wav(*, environment: str, enabled: bool) -> bytes:
    require_structural_test(environment, enabled)
    # Two 0.25-second sine tones with 0.25 seconds of silence between them, mono 16 kHz PCM.
    rate = 16_000
    samples = []
    for index in range(12_000):
        segment = index // 4000
        sample = 0 if segment == 1 else int(5000 * math.sin(2 * math.pi * 440 * index / rate))
        samples.append(struct.pack("<h", sample))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(b"".join(samples))
    return buffer.getvalue()


def load_structural_fixture(*, environment: str, enabled: bool) -> tuple[list[Lexeme], list[Asset]]:
    require_structural_test(environment, enabled)
    provenance = {
        "source": "authored synthetic software test fixture",
        "license": "project-development-only",
        "generator_version": "structural-tone-v1",
        "human_review": "not-applicable-software-fixture",
        "assessment_semantics": "synthetic-state-machine-test-only",
        "scaffolded": "true",
        "notice": NOTICE,
        "audio_sha256": sha256(structural_tone_wav(environment=environment, enabled=enabled)).hexdigest(),
    }
    lexeme = Lexeme(
        id="structural-tone",
        language="x-structural",
        form="fixture-token",
        senses=[
            Sense(
                id=SENSE_ID,
                meaning="Opaque software-test target; no language learning meaning",
                usage_patterns=["structural-pattern"],
            )
        ],
        frequency=[
            Frequency(
                dataset="structural-test-order",
                version="1",
                rank=1,
                license="project-development-only",
                source="synthetic ordinal, not corpus frequency",
            )
        ],
        provenance=provenance,
    )
    assets = []
    for skill in Skill:
        count = 5 if skill in (Skill.listening, Skill.reading) else 1
        for index in range(1, count + 1):
            text = f"{NOTICE}. fixture-token {index}. The synthetic clip has two tones separated by silence."
            prompts = [
                ("What kind of recording is this?", ["Synthetic tones", "Mandarin speech"]),
                ("How many tones are in the structural clip?", ["Two", "One"]),
                ("What separates the tones?", ["Silence", "Spoken words"]),
            ]
            questions = [
                Question(
                    id=f"{skill.value}-{index}-q{q}",
                    prompt=prompt,
                    options=options,
                    answer=0,
                    evidence=utf16_span(text, 0, len(text)),
                    tests_target=q == 0,
                )
                for q, (prompt, options) in enumerate(prompts)
            ]
            asset = Asset(
                id=f"structural-{skill.value}-{index}",
                version=1,
                family_id=f"structural-{skill.value}-family-{index}",
                language="x-structural",
                skill=skill,
                sense_id=SENSE_ID,
                usage_pattern_id="structural-pattern",
                text=text,
                questions=questions if skill in (Skill.listening, Skill.reading) else [],
                tokens=[
                    Token(
                        id=f"structural-{skill.value}-{index}-token",
                        span=utf16_span(text, 0, len(text)),
                        lexeme_ids=[lexeme.id],
                        sense_ids=[SENSE_ID],
                    )
                ],
                checksum="",
                status="published",
                demo=True,
                audio_key=AUDIO_KEY if skill == Skill.listening else None,
                provenance=provenance,
            )
            asset.checksum = asset_checksum(asset)
            assets.append(asset)
    return [lexeme], assets
