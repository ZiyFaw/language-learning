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

## Assessment provenance and retained evidence

[ADR0005](../decisions/0005-assessment-provenance.md) adds optional `SpeakingEvidence.prompt_version` and optional `pipeline_version` to both speaking and writing evidence under wire 1.0.1/policy 1.1.0. Missing new references in legacy payloads remain null; no historical prompt/pipeline provenance is invented. The existing writing `prompt_version="assessment-v1"` default remains compatible, but is not a retrospective evaluation result.

For new evidence, the application overwrites provider-authored version claims after decoding: configured model identity, rubric 1.1.0, `speaking-assessment-v1` or writing `assessment-v1`, and `assessment-pipeline-v1`. Mock evidence uses `structural-assessment-v1`; empty recognition records `no-recognizable-utterance` with a null assessment prompt. These references identify the checked-in grading policy/instruction and bounded request/evidence-validation pipeline; they do not certify Mandarin grading quality. Prompt, model or pipeline changes still require reviewed held-out evaluation before ordinary-learner rollout.

Retention preserves outcome/denominator and application-owned version references in every evidence copy, while removing submitted text, quotes, feedback, freeform categories/uncertainty reasons and unknown metadata. Corrections inherit the source submission's retention age, and recent operation receipts cannot extend old text retention. An expired conversation-creation receipt retains the resource ID so clients can fetch acknowledged current state. Export/deletion cover cross-actor support references, and retention skips busy accounts for a later retry rather than racing deletion.

Guided conversation creation and first writing submission activate an eligible ready cycle once; revisions cannot reopen a completed/stopped cycle. Provider transport/protocol failures pause or retry bounded durable work without fabricating a score. Native lost/expired creation-receipt recovery and paused-audio checks passed in macOS run 41840732600 at 0badeaa (27 unit tests and 9 UI tests overall). Final PR-head CI remains mandatory before merge.
