# Catalog, content and publication

Contract version 1.0.0; product baseline 1.1 sections 4, 6, 10, 11, 13 and 15.

`content.catalog.Catalog` imports stable lexical identities, searches form/pinyin/translation, named frequency dataset, explicit HSK edition and caller-supplied learning status. `content.sources.CurriculumImport` validates frequency corpus/domain/date/normalization/tokenizer/license and framework source metadata. Production source manifests require explicit rights review. The two-entry demo uses synthetic ordering and unmapped HSK; it is not a licensed corpus import.

`packages.language_packs.text` supplies exact UTF-16 conversion, rejects surrogate splits, preserves combining sequences as stored, and returns overlapping lexical phrase candidates. A caller can refine the span before resolving an entry/sense. Unknown text remains unresolved. Queue keys deduplicate resolved lexical sense selections across source assets without manufacturing a dictionary entry. A structural RTL adapter checks language-independent interfaces without a second curriculum.

`content.validation` verifies immutable content checksum, target/sense/pattern dependencies, target presence, token references and offsets, question keys/evidence spans and audio existence. These structural checks cannot establish semantic truth, naturalness, pronunciation or level quality. Those require the editorial review. `content.selection` chooses distinct unseen content families and excludes withdrawn/demo material by default. Each enabled receptive skill needs three primary families plus two replacements. Disabled modules do not affect eligibility. Two replacements exhaust the initial policy; unavailable work stays pending. Known vocabulary and prerequisites constrain selection; maintenance senses provide a preference, not assessment credit.

`content.workflow.transition` requires explicit trusted server roles. Automated review cannot approve publication. Qualified human reviews bind exact asset ID, version and checksum; boolean fields and enums are runtime validated. Publishing revalidates dependencies, requires a persisted human review and rejects demos. Withdrawal and quarantine retain immutable historical payloads and require a reason/audit. The backend stores transitions transactionally and enforces revision/idempotency checks.

## Generation workflow

A versioned `GenerationBrief` declares target, sense/pattern, modality, scenario, allowed vocabulary, prerequisites, length and source license. An editor submits a job and an authorized publisher approves it. `GenerationWorker` claims an approved durable job with an expiring token, binds the approval to the claimed receipt, invokes a replaceable generator, validates the result and commits a draft with issues through the repository boundary. Provider timeout/schema failure yields redacted retry codes. The backend repository owns retry limits, lease recovery and one atomic draft commit; completed generation never means publication.

`OpenAICandidateGenerator` uses server-side configured HTTPS and structured schema outputs. The model name is configured and retained as generator version. It sends no learner data and has no account or publication tools. No live call was made: approved credentials, budget and provider validation are external prerequisites. Contract tests use an HTTP transport double and prove request/schema/failure behavior only.

Run the worker from repository root after migrations and explicit job approval:

```sh
AI_TEXT_MODEL=<approved-pinned-model> AI_API_KEY=<provided-securely> \
  uv run python -m content.worker --repository services.api.app.content_jobs:create_store --once
```

Supply secrets through the runtime, not literal shell history in actual use. The continuous worker polls idle queues every two seconds. It never implicitly substitutes mocks. The API owns PostgreSQL job storage and migrations. To validate file imports before review:

```sh
uv run python -m content.validators catalog.json --asset candidate.json --audio-key approved/audio.wav
```

`apps/admin` is the React/TypeScript console using real API endpoints for candidates, review, publication, withdrawal, jobs and assessment disputes. Client role messaging is informational; server roles decide access. Tokens remain in memory. Evidence inspection and corrections require support/assessment roles and audit records.

## Evidence and open external gates

`tests/content` covers Unicode and ambiguity, replacement exhaustion, all-enabled and selected module eligibility, disabled skills, source edition/rights validation, immutable human reviews, publication roles, demo isolation, structured provider errors and job receipt/retry behavior. Administrative TypeScript build and request/checklist tests pass. PostgreSQL job lease tests belong to backend integration; browser journeys must run against the real service. Human Mandarin review, reviewed audio and real provider quality are unverified external gates. Development listening transcripts have no audio and fail production audio validation.


## Draft audio production

`content.audio.produce_audio_draft` connects the replaceable synthesis capability to private object storage. It requires a new immutable asset ID/version, bounds input/output and parsed duration, verifies the storage checksum, preserves the content family and lineage, and records model/voice/duration/byte count/checksum. Both audio and alignment review remain pending. Synthesis is never approval.

After generation, use the same approved server environment and scoped storage credentials:

```sh
uv run python -m content.audio_worker listening-draft.json \
  --new-asset-id listening-audio-v2 --new-version 2 --output listening-audio-v2.json
```

The command refuses mock synthesis and existing output receipts. Import the resulting draft through the admin API, validate its stored audio dependency, then obtain qualified human pronunciation, timing, clipping, transcript alignment and question review. Live synthesis/storage verification remains blocked until approved resources exist; unit tests inject a structural byte payload and do not claim Mandarin audio quality.

## Question localization

English is the base question language for the demo, with generated `zh` variants. Every variant preserves option count and answer positions; no translation carries an independent answer key. Production Mandarin receptive bundles require both forms, and all text/options are included in the reviewed checksum. Any changed translation requires a new asset version and review. Demo receptive additions use v2 IDs so importing does not rewrite earlier attempts. Backend delivery freezes question language when an attempt starts; subsequent preference changes apply to new attempts.

## Administrative security review

The final review checked actual integrated import/publication/withdrawal, source rights, assessment correction, privacy and identity behavior. Content-owned fixes reject blank/ambiguous source records, duplicate dataset editions, mismatched frequency licenses and arbitrary truthy rights claims; production API integration is owned by the backend. Asset validation rejects audio references outside `content/` so a publisher cannot expose a private `learners/` recording through curriculum delivery. The exact guarded structural tone key remains a test-only demo exception.

The admin console now includes catalog source metadata import, dedicated introduction operations, safe validation issue display and explicit assessment invalidation. Server ownership/roles/revisions remain authoritative. Backend-owned review findings include tombstone enforcement on protected reads, persisted reviewed source manifests, private audio namespace enforcement for introductions/media delivery, and affected-assessment investigation when content is withdrawn. Those findings require backend tests and are not considered passed merely because the interface exposes a control.
# Semantic identity and editorial inspection

Catalog imports may update display forms, rankings and versioned source metadata, and add distinct senses. An existing sense's meaning, usage-pattern inventory and common-sense classification are immutable through ordinary import because reviewed assets and historical mastery reference that stable ID. Corrections that change those semantics require an explicit data migration with impact review, or a new sense ID. Removing a historical sense is rejected. This preserves canonical assessment context while allowing ordinary metadata maintenance.

The editorial console inspects all question locales and complete instructional payloads. Draft content audio is previewed through an authenticated editorial descriptor endpoint; a short-lived storage URL is passed to the browser audio element without the operator token. Qualified Mandarin reviewers still supply the actual content and audio judgment. Introduction reviewers can inspect provenance and audio without acquiring the editor role.
