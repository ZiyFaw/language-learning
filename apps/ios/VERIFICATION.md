# Native verification record

This record describes the native lane. The coordinator's CI runs are the authority for pass/fail results; source review from Linux is not an iOS build.

## Executable checks

- `DomainTests`: all 16 skill selections, immutable cycle scope, UTF-16 surrogate boundaries, paused reminders, rounded-score display without evidence mutation.
- `LocalStoreTests`: restart durability, atomic assistance/outbox recording, same-key payload conflict, cache eviction preserving drafts and queued work, and account A/B isolation.
- `GeneratedContractTests`: shared module-selection fixtures, nullable answer values, immutable cycle wire decoding and forward-compatible unknown enums.
- `LaunchTests`: isolated native launch and explicit authentication.
- `IntegratedJourneys` (requires `LL_UI_BACKEND=1`): actual FastAPI/PostgreSQL module selection persistence for all 16 choices; empty-mode/free-conversation availability; original-scope resume; flag cancellation/reveal/replacement followed by remaining items; writing pending/result/revision; speaking early exit; large text controls; complete four-skill structural cycle with actual player and checksum-verified tone, deterministic speaking evidence and writing worker.

The structural audio case uses `structural-tone-sense`, never a Mandarin lesson. It requires `APP_ENV=test` and `ENABLE_STRUCTURAL_AUDIO=true`. A passed structural journey establishes transport and lifecycle behavior only.

## External verification gates

- A successful macOS Xcode build/test run of the final integrated commit is required. CI initially exposed generated Swift identifier errors; these are owned and corrected by the contract generator, not by hand-editing generated code.
- Physical iPhone checks: microphone denial, interruption, Bluetooth/headphones, route removal, low storage, expiry/deletion and background transitions.
- VoiceOver navigation, selectable Chinese phrases and Dynamic Type on supported devices. Large-type simulator tests do not establish VoiceOver usability.
- Configured Cognito/Sign in with Apple authorization and refresh, real recognition/tutoring/synthesis/grading, qualified Mandarin-reviewed content and language-quality evaluation.
- TestFlight signing/distribution, deployment privacy terms and production collection/retention disclosure review.

## Remaining compatibility consideration

Downloaded receptive material currently reserves canonical attempt IDs and freezes their question-language snapshot. A distinction between reservation and first opening is needed if changing question language after a download must retarget unopened reserved items. The current client never rewrites an existing attempt or its answer history. This limitation is reported to the coordinator; it is not a passed product acceptance criterion.
