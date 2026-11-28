# AI and assessment implementation

The `packages.ai_adapters` capability protocols separate recognition, synthesis, tutoring and assessment. `AIService` has an explicit deterministic development provider and an HTTPS OpenAI-compatible integration. Provider selection is provisional: no Mandarin benchmark or provider approval has been established.

`ConversationOrchestrator` is a serializable state transition service. PostgreSQL owns its persisted revision and normalized opportunity ledger. Exactly three independent successes close guided sessions; previous incorrect, absent and assisted uses remain assessable. Repeated identical utterances and exact supplied corrections are assisted. An uncertain or invalid-prompt result has no rating. Guided safeguards are eight assessable opportunities or 480 active seconds. Paused time is excluded, including multi-day technical outages. Free conversation has no quota or score and uses recent sense IDs/interests, a chosen duration and a 100-turn operational bound. The backend must authorize every call, persist before responding, and apply canonical scoring through the learning engine only once.

Free conversation retains separate `FreeFeedback` observations, never `SpeakingEvidence`. The backend supplies `sense_catalog` keyed by sense ID with written `forms` and a `description`. Every practiced sense must belong to that catalog, and its exact UTF-16 evidence must contain a catalog form in the learner's utterance. The model disambiguates the intended meaning; structural checks do not claim qualified Mandarin validation. Recent context alone cannot appear as practiced vocabulary. The summary aggregates only observed senses and corrections, with per-opportunity provenance. Correction intensity is enforced after validation: `none` suppresses feedback, `low` permits one meaning-blocking correction, `normal` permits two, and `high` permits three. Empty or unusable recognition supplies no observations.

If optional feedback fails after a free utterance is received, the utterance and its idempotency receipt remain committed, with `feedback_pending` set. The session pauses; resuming retries the observation and then opens a fresh turn, without another recording or duplicate learning effect. Ending while feedback remains unavailable labels the summary `feedback_pending` rather than inventing corrections. These quoted observations live in conversation state and are erased with its 30-day retention policy. Legacy sessions lacking a sense catalog cannot claim observed catalog senses.

Opportunity IDs use a persisted sequence separate from the count of assessed turns. Every resumed fresh prompt advances this sequence, including a grading outage before any assessment was committed. This prevents a native retry from reusing an earlier HTTP idempotency key whose acknowledged result was a paused session. Legacy states initialize the counter from their last issued opportunity ID.

If the automatic time safeguard is reached after only uncertain recognition or invalid prompts, with no attributable assessment, the sitting pauses without a score. Its technically unusable time is retained separately; explicit resume begins a fresh active-time budget. A voluntary confirmed end still records the documented incomplete result, and an automatic time limit after valid responses retains their partial score. The safeguard never converts recognition failure alone into failed vocabulary evidence.

`recover(state, now=...)` pauses a conversation restored after a client interruption. It accrues active time only through the last acknowledged server observation, excluding unobserved absence after a crash. The backend revision-checks this transition; the native client synchronizes pending turns first, records a stable recovery operation, and requires explicit resume before a fresh prompt. Failed and successful opportunities remain unchanged.

`packages.ai_adapters.retention.redact_conversation(state, cutoff)` removes expired text per turn, rather than erasing every response when an old conversation is resumed. It preserves outcome/opportunity/timestamp metadata and normalized utterance/correction fingerprints so failures, scoring denominators, and assisted-repeat checks survive retention. Fingerprints are derived learner data, not anonymous data, and account deletion erases them. Public catalog context remains available for safe resumed tutoring; expired prompts, quoted evidence, corrections, and optional personal interests are removed. Fresh turns in an old session retain their own retention window. Backend maintenance owns scheduling and database persistence of this pure transformation.

Writing returns only content and usage scores, each 0–2, exact UTF-16 evidence, feedback and a suggested improvement. Invalid evidence is a recoverable provider error. The worker takes immutable submission IDs; it never rewrites a first submission into a revision. `WritingWorker` requires a store with:

- `claim(worker_id, lease_seconds) -> {id, lease_token, payload: {id, text, sense_id, prompt, sense_description}} | None`
- `complete(job_id, lease_token, WritingEvidence)` with atomic consent/account/lease recheck and unique canonical assessment commit.
- `retry(job_id, lease_token, error_code)` with bounded exponential delay and terminal dead-letter state controlled by durable storage.

SQS messages contain job identifiers only. They are wakeups for the durable PostgreSQL queue; poll-based processing also recovers missing wakeups. Retrying after a worker crash reclaims the database lease and cannot grant duplicate credit. Payloads and retained quoted evidence must be purged by the backend retention/deletion job. The provider layer logs no learner text or audio, disables provider stored completions, uses 20-second requests with at most one immediate retry, bounds audio/text/tokens, and supports an operator kill switch. Provider-side retention/region/processing terms remain an explicit live-release dependency.

## Configuration and commands

Development defaults to `AI_PROVIDER=mock`. Mock outcomes are structural fixtures and are labeled as such; mocks are refused in staging and production. Mock ASR abstains and mock TTS is unavailable, so no test tone is presented as Mandarin speech. In test/dev only, `[incorrect]`, `[absent]`, `[assisted]`, `[uncertain]`, `[timeout]`, and `[malformed]` exercise recovery branches.

Live integration uses `AI_PROVIDER=openai`, `AI_API_KEY`, `AI_TEXT_MODEL`, `AI_RECOGNITION_MODEL`, `AI_SPEECH_MODEL`, `AI_VOICE`, optionally `AI_BASE_URL` (HTTPS only), and `AI_DISABLED=true` for the kill switch. Credentials are backend-only. Use evaluated model versions in staging; defaults are candidates, not an endorsed benchmark result. Live tutor context must include intended sense metadata and `allowed_vocabulary`; unfamiliar generated terms require explicit glosses, otherwise the turn regenerates once and then pauses before synthesis. Grading prompts delimit answers as untrusted data and expose no account tools.

Run from repository root:

```sh
uv run pytest tests/ai -q
uv run python -m services.workers
uv run python -m evals.harness reviewed-results.jsonl reviewed-manifest.json --output report.json
```

The worker factory is `services.api.app.jobs:create_job_store`; the backend owns this implementation and its PostgreSQL migrations. Tests run with simulated HTTP response contracts, not external provider calls.

## Evaluation and release limitations

`evals.harness` reports exact agreement per writing dimension, target-use false acceptance, abstention, reviewer disagreement, p95 latency, subgroup results and 95% Wilson intervals. No samples is undefined, never a pass. Mock/unreviewed/non-held-out manifests cannot produce release evidence. Point-estimate gates remain 85% per dimension and below 5% false acceptance, with human review of uncertainty and subgroup coverage required.

Unavailable: real AI credentials and approved processing terms; qualified Mandarin reviewers and held-out material; physical-device speech pipeline measurement. No live accuracy, latency, pronunciation, native-speaker naturalness or pilot-readiness claim is made. Prompt/model/tokenizer changes require reviewed regression evidence before deployment. Recognition usability currently reflects structural/provider diagnostics, not calibrated pronunciation quality; uncertain device/audio diagnostics must be propagated by backend as an excluded opportunity.
