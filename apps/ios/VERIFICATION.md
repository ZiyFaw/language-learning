# Native verification record

This record describes the native lane. The coordinator's CI runs are the authority for pass/fail results; source review from Linux is not an iOS build.

## Personal offline practice — 2026-11-19

Implemented on `feat/personal-offline-practice`, based on `6e5fb92`:
bundled personal practice in Debug and Release, isolated on-device history/drafts/audio,
local answer checking, self-rated productive practice, daily review planning, export/deletion,
and a separate connected-learning entry point. Content remains draft and self-review
does not award canonical mastery. The bundled 50-entry package excludes three quarantined
entries from personal practice.

Checks executed in Linux:

- Full Python suite against disposable PostgreSQL 16.8: **263 passed, zero skipped**;
  JUnit gate verified all 25 required system cases. One pre-existing Starlette
  deprecation warning remains. Ruff lint/format, contract-model mypy and secret scan passed.
- Both pack generators' `--check` passed: 250 modules, 50 MP3/script bindings,
  exact source labels and quarantine exclusions. No audio/content generation service was called.
- Swift 6.1.3 parsing in Swift 5 mode passed for all 31 Swift files, with and without
  `DEBUG`. This is syntax validation, not native typechecking.
- Eight personal-core XCTest cases passed in a temporary Linux harness using the actual
  domain/model source and Transport encoder, OpenSSL SHA-256, and explicit stand-ins for
  SwiftUI observation, local storage and audio. Real bundled content loaded all 50 entries
  and verified MP3 checksums and local answer feedback for all 47 eligible entries.
  The harness does not verify GRDB, SwiftUI rendering or AVFoundation behavior.
- Independent source review covered account/recording isolation, mode-switch cancellation,
  content identity, saved-attempt decoding, idempotent completion and review dates.
- Actionlint passed. Mocked workflow cases covered standalone Release versus private-LAN
  Debug dispatch, URL validation and the unchanged exact-commit CI gate.

Native checks authored and wired into CI, pending an actual successful macOS run:

- `PersonalPracticeTests`, `ConnectedModeLifecycleTests`, plus audio-account and
  starter-revision regressions in the existing native unit targets.
- `PersonalPracticeJourneys`: both offline journeys run before backend services start;
  they cover four skills, relaunch, saved drafts/answers, repeat listening, productive
  self-rating, pinyin search and confirmed local deletion. Microphone recording itself
  is intentionally not faked by these journeys.
- Unsigned Debug and Release iPhone builds, exact bundle catalog/attribution/audio checks,
  and the existing connected-learning simulator suite.

Physical microphone/permissions, interruptions, headphones/Bluetooth, VoiceOver, signing
and iPhone installation remain device/Apple-access checks. The previous native evidence
below belongs to older commits and does not establish this change's native pass.

## Executable checks

- `DomainTests`: all 16 skill selections, immutable cycle scope, UTF-16 surrogate boundaries, paused reminders, rounded-score display without evidence mutation.
- `LocalStoreTests`: restart durability, atomic assistance/outbox and writing submission, durable conversation creation and lost/expired receipt recovery, same-key payload conflict, cache eviction preserving drafts and queued work, and account A/B isolation.
- `AuthenticationTests`: one in-flight rotating-token exchange across concurrent API requests, late-response rejection after sign-out, and retry after provider failure.
- `GeneratedContractTests`: shared module-selection fixtures, nullable answer values, immutable cycle wire decoding, forward-compatible unknown enums and legacy/current assessment version references.
- `LaunchTests`: isolated native launch and explicit authentication.
- `IntegratedJourneys` (requires `LL_UI_BACKEND=1`): actual FastAPI/PostgreSQL module selection persistence for all 16 choices; empty-mode/free-conversation availability; original-scope resume; flag cancellation/reveal/replacement followed by remaining items; writing pending/result/revision; speaking early exit; interrupted speaking preserving committed outcomes and requiring resume; large text controls; complete four-skill structural cycle with actual player and checksum-verified tone, deterministic speaking evidence and writing worker.

The structural audio case uses `structural-tone-sense`, never a Mandarin lesson. It requires `APP_ENV=test` and `ENABLE_STRUCTURAL_AUDIO=true`. A passed structural journey establishes transport and lifecycle behavior only.

## Actual macOS evidence

GitHub Actions [run 41840732600](https://github.com/ZiyFaw/language-learning/actions/runs/41840732600), source `0badeaa469ad689e10a297191b745d2fedcde488`, **passed** the native build, **27 unit tests and all 9 UI tests**, with zero failures. The unit suite completed at 2026-11-04T13:45:28Z; the UI suite completed at 13:53:22Z. Its [xcresult artifact](https://github.com/ZiyFaw/language-learning/actions/runs/41840732600/artifacts/13329492063) contains the recorded results. Python, admin, infrastructure and the aggregate CI gate also passed. The final PR head must independently pass applicable CI before merge; [PR #1](https://github.com/ZiyFaw/language-learning/pull/1) records that decision and resulting commit.

This run retains the interrupted-speaking `active` parent-cycle assertion, preserved 1/1 committed evidence, absence of a premature terminal score and disabled recording until explicit resume acknowledgement. The interrupted journey passed in 32.877 seconds. New units also cover atomic writing submission, lost conversation-create responses, current/legacy expired receipts and account isolation. Xcode16.4/iOS18.5, pinned XcodeGen2.42.0 and GRDB7.0.0 were used with `CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES DEVELOPMENT_TEAM=''`. The macOS mock backend uses Python3.12.10 as the documented runner exception; Linux/Docker remain3.12.14.

The following failed runs are historical diagnosis, superseded by the successful runtime-source run above.

GitHub Actions [run 41791860517](https://github.com/ZiyFaw/language-learning/actions/runs/41791860517), integrated commit `21fde67`, built the native application with Xcode 16.4 on the iOS 18 simulator. All 18 unit tests passed, including rotating refresh concurrency, generated fixture decoding, UTF-16 boundaries, account isolation, cold-start cache hydration, and reserved-item activation ordering.

The full four-module structural cycle, speaking early termination, writing worker assessment and large Dynamic Type UI journeys passed against real FastAPI/PostgreSQL. The overall job failed: settings automation tapped a SwiftUI row wrapper instead of the nested native switch; a progress-header selector mismatched automatic uppercase rendering; the first async assertion failure leaked work into later tests. Commit `9d7c365` fixed these test interactions and contained async failures, retaining all original server assertions and adding progress-scope checks. This historical run did not verify subsequent local-recording retention or interrupted-conversation recovery changes.

GitHub Actions [run 41793821905](https://github.com/ZiyFaw/language-learning/actions/runs/41793821905), source `25d978cdd6293573b8eb6c525fe5578872d0e862`, subsequently built the app and passed all 20 unit tests and 8 of 9 UI journeys. Run 41837509029 at `5b613e4` passed 21 units and 8 of 9 UI journeys. Both failed the interrupted-speaking journey: its parent cycle remained `ready` after guided conversation had begun. Source inspection confirmed that receptive attempt creation activated the parent cycle but guided conversation creation omitted that transition. The integrated backend lifecycle fix and strengthened native assertions passed in run 41840732600; the expected state was not weakened.

## External verification gates

- Applicable macOS Xcode build/test checks remain mandatory on each final PR head; the runtime-source pass above is not a physical-device or language-quality result. Generated Swift changes come from the contract generator, never manual output edits.
- Physical iPhone checks: microphone denial, interruption, Bluetooth/headphones, route removal, low storage, expiry/deletion and background transitions.
- VoiceOver navigation, selectable Chinese phrases and Dynamic Type on supported devices. Large-type simulator tests do not establish VoiceOver usability.
- Configured Cognito/Sign in with Apple authorization and refresh, real recognition/tutoring/synthesis/grading, qualified Mandarin-reviewed content and language-quality evaluation.
- TestFlight signing/distribution, deployment privacy terms and production collection/retention disclosure review.

## Download activation

Downloads reserve canonical IDs without starting the questions. Opening a reserved item selects a reviewed downloaded locale against an acknowledged preference revision, then atomically queues activation and freezes the local snapshot. The outbox replays activation before answers for the same attempt. A pending preference change must synchronize before another reserved item is opened; started items retain their original language. Missing downloaded translations defer the item instead of silently changing its language.

## Interrupted conversations

Restored active sessions synchronize earlier durable turns, then call the explicit recovery endpoint with a stable idempotency key. Recovery pauses without interpreting unobserved wall-clock absence as a failed learner response. The learner explicitly resumes for a fresh prompt. Background/navigation interruption records the recovery marker before attempting a normal pause; microphone and turn submission remain disabled while recovery is pending.
