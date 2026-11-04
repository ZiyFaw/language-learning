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

## Actual macOS evidence

GitHub Actions [run 41791860517](https://github.com/ZiyFaw/language-learning/actions/runs/41791860517), integrated commit `21fde67`, built the native application with Xcode 16.4 on the iOS 18 simulator. All 18 unit tests passed, including rotating refresh concurrency, generated fixture decoding, UTF-16 boundaries, account isolation, cold-start cache hydration, and reserved-item activation ordering.

The full four-module structural cycle, speaking early termination, writing worker assessment and large Dynamic Type UI journeys passed against real FastAPI/PostgreSQL. The overall job failed: settings automation tapped a SwiftUI row wrapper instead of the nested native switch; a progress-header selector mismatched automatic uppercase rendering; the first async assertion failure leaked work into later tests. Commit `9d7c365` fixes these test interactions and contains async failures, retaining all original server assertions and adding progress-scope checks. A new integrated run of the latest source remains required. This run did not verify subsequent local-recording retention or interrupted-conversation recovery changes.

GitHub Actions [run 41793821905](https://github.com/ZiyFaw/language-learning/actions/runs/41793821905), source `25d978cdd6293573b8eb6c525fe5578872d0e862`, subsequently built the app and passed all 20 unit tests and 8 of 9 UI journeys. The sole failure was the interrupted-speaking journey: its parent cycle remained `ready` after guided conversation had begun. Source inspection confirmed that receptive attempt creation activated the parent cycle but guided conversation creation omitted that transition. The backend lane owns the lifecycle fix; the native assertion remains `active`. The interrupted journey now also checks that the one committed opportunity survives, no terminal score appears, recording stays disabled until explicit resume, and recording becomes enabled only after resume acknowledgement. These strengthened assertions and the atomic writing-submission test added after that CI source require a fresh integrated macOS run; Linux source inspection is not native verification.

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
