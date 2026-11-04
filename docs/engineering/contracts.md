# Wire contract 1.0.1 / learning policy 1.1.0

Source: packages/contracts/models.py. `scripts/generate_contracts.py` derives schemas and Swift Codable types; no manual edits to outputs. Python contract source remains canonical; registered runtime routes supply OpenAPI. Current and previous two mobile versions must be supported; enum decoders preserve unknown strings. Optional fields may be added, required fields/enums removed only with versioned migration.

## State invariants

- New preferences: all four. An omitted update preserves; explicit `[]` pauses. Updates compare the entire set's revision, never union device selections.
- Create cycle: expected preference revision, nonempty ordered immutable scope. Mismatch resume: explicitly continue original or stop incomplete. No denominator rewrite.
- Attempt: ready → active → submitted; reveal is atomic irreversible assisted before returning transcript. An assisted unsubmitted slot needs a fresh unseen family; a submitted result is immutable and replacement is extra practice.
- Technical failure: paused/pending, no score. Only assessable terminal evidence contributes. A voluntary speaking end can yield 0/3; recognition uncertainty cannot.
- Every mutation uses Idempotency-Key; reuse with changed payload rejects. Every existing-resource mutation uses expected_revision. Client sends observations, never canonical scores.
- Scores retain numerator/denominator, validity and tested scope. Missing required modules block final score. Exact 100 only; rounded displays never establish mastery.
- UTC offset timestamps; learner IANA timezone is separate. Spans use UTF-16 units in immutable text, invalid surrogate boundaries rejected.

## Shared structural fixtures

`contracts/fixtures/module-selections.json` covers every subset. `scoring.json` preserves exact examples and thresholds. No fixture is a reviewed Mandarin curriculum. Swift fixtures must be decoded on macOS CI before claiming client compatibility; Linux schema generation alone is insufficient.
