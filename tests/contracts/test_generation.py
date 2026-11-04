import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_generated_artifacts_do_not_drift():
    paths = [
        ROOT / "contracts/schemas/wire-v1.json",
        ROOT / "apps/ios/Generated/Wire.swift",
        ROOT / "contracts/openapi/v1.json",
    ]
    before = [p.read_bytes() for p in paths]
    subprocess.run([sys.executable, "scripts/generate_contracts.py"], cwd=ROOT, check=True)
    assert [p.read_bytes() for p in paths] == before


def test_structural_fixtures_decode_and_preserve_scope():
    from packages.contracts import Preferences, Cycle

    rows = json.loads((ROOT / "contracts/fixtures/module-selections.json").read_text())
    assert len(rows) == 16
    for row in rows:
        pref = Preferences.model_validate(row["preferences"])
        assert list(pref.enabled_modules) == row["required_modules"]
        if row["creates_cycle"]:
            c = Cycle(
                id="cycle",
                sense_id="sense",
                required_modules=tuple(pref.enabled_modules),
                preference_revision=pref.revision,
            )
            assert Cycle.model_validate_json(c.model_dump_json()) == c


def test_swift_nullable_array_element_generation():
    text = (ROOT / "apps/ios/Generated/Wire.swift").read_text()
    assert "var `answers`: [Int?]" in text
    assert "case unknown(String)" in text


def test_generated_swift_type_identifiers_are_legal_and_unique():
    import re

    source = (ROOT / "apps/ios/Generated/Wire.swift").read_text()
    names = re.findall(r"public (?:struct|enum) ([^:]+):", source)
    assert names and len(names) == len(set(names))
    assert all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) for name in names)
    assert "Asset-InputWire" not in source
