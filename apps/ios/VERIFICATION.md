# Native verification record

This record describes the native lane. The coordinator's CI runs are the authority for pass/fail results; source review from Linux is not an iOS build.

## Executable checks

- `DomainTests`: all 16 skill selections, immutable cycle scope, UTF-16 surrogate boundaries, paused reminders, rounded-score display without evidence mutation.
- `LocalStoreTests`: restart durability, atomic assistance/outbox recording, same-key payload conflict, cache eviction preserving drafts and queued work, and account A/B isolation.
- `AuthenticationTests`: one in-flight rotating-token exchange across concurrent API requests, late-response rejection after sign-out, and retry after provider failure.
- `GeneratedContractTests`: shared module-selection fixtures, nullable answer values, immutable cycle wire decoding and forward-compatible unknown enums.
- `LaunchTests`: isolated native launch and explicit authentication.
- `IntegratedJourneys` (requires `LL_UI_BACKEND=1`): actual FastAPI/PostgreSQL module selection persistence for all 16 choices; empty-mode/free-conversation availability; original-scope resume; flag cancellation/reveal/replacement followed by remaining items; writing pending/result/revision; speaking early exit; interrupted speaking preserving committed outcomes and requiring resume; large text controls; complete four-skill structural cycle with actual player and checksum-verified tone, deterministic speaking evidence and writing worker.

The structural audio case uses `structural-tone-sense`, never a Mandarin lesson. It requires `APP_ENV=test` and `ENABLE_STRUCTURAL_AUDIO=true`. A passed structural journey establishes transport and lifecycle behavior only.

## External verification gates

- A successful macOS Xcode build/test run of the final integrated commit is required. CI initially exposed generated Swift identifier errors; these are owned and corrected by the contract generator, not by hand-editing generated code.
- Physical iPhone checks: microphone denial, interruption, Bluetooth/headphones, route removal, low storage, expiry/deletion and background transitions.
- VoiceOver navigation, selectable Chinese phrases and Dynamic Type on supported devices. Large-type simulator tests do not establish VoiceOver usability.
- Configured Cognito/Sign in with Apple authorization and refresh, real recognition/tutoring/synthesis/grading, qualified Mandarin-reviewed content and language-quality evaluation.
- TestFlight signing/distribution, deployment privacy terms and production collection/retention disclosure review.

## Download activation

Downloads reserve canonical IDs without starting the questions. Opening a reserved item selects a reviewed downloaded locale against an acknowledged preference revision, then atomically queues activation and freezes the local snapshot. The outbox replays activation before answers for the same attempt. A pending preference change must synchronize before another reserved item is opened; started items retain their original language. Missing downloaded translations defer the item instead of silently changing its language.

## Interrupted conversations

Restored active sessions synchronize earlier durable turns, then call the explicit recovery endpoint with a stable idempotency key. Recovery pauses without interpreting unobserved wall-clock absence as a failed learner response. The learner explicitly resumes for a fresh prompt. Background/navigation interruption records the recovery marker before attempting a normal pause; microphone and turn submission remain disabled while recovery is pending.
