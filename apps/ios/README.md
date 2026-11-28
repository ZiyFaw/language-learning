# Native iOS application

Requires macOS, Xcode 16.4, iOS 18 simulator and XcodeGen 2.42.0. The compiler language mode is Swift 5; GRDB is pinned to 7.0.0 in project.yml. No Linux result verifies native compilation.

From repository root:

```sh
cd apps/ios
xcodegen generate
xcodebuild -project LanguageLearning.xcodeproj -scheme LanguageLearning -destination 'platform=iOS Simulator,name=iPhone 16' CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES DEVELOPMENT_TEAM='' test
```

Use ad-hoc simulator signing so Keychain-backed authentication tests exercise the real entitlement path without Apple distribution credentials. CI selects an installed iOS 18 iPhone dynamically, runs the personal practice journey before starting backend services, then runs the unit and connected simulator suites and saves both result bundles. CI also builds unsigned Debug and Release device apps. For a physical device choose an Apple team and unique bundle identifier. Microphone permission and audio routes require device testing.

## Offline personal practice

A fresh install opens personal practice without sign-in or backend setup. Debug and Release bundle the same draft starter material and synthetic Mandarin audio. Personal practice offers 47 of the 50 bundled entries. Three entries remain quarantined. Listening and reading give local question feedback. Speaking and writing use self-review, and practice completion carries no formal mastery credit.

Practice data stays on the device. Settings provides **Export practice history** and **Delete personal practice data**. The app does not synchronize personal practice data with the connected app or other devices.

Run the standalone simulator journey by adding `-only-testing:LanguageLearningUITests/PersonalPracticeJourneys` before `test` in the command above. It requires no service environment variables. The journey uses the `--personal-practice-test` launch argument to open an isolated personal practice session in Debug.

From the repository root, use `uv run python scripts/content/build_personal_pack.py --check` to verify the bundled package. For Windows signing or on-device checks, see the [iPhone install runbook](../../docs/runbooks/starter-iphone-test.md).

## Connected mode

Choose **Open connected learning** in personal practice Settings. Connected Debug defaults to `http://127.0.0.1:8000` and includes an explicitly labeled development account button. Start the backend with development authentication, then use `learner-1`. Connected device builds need a reachable development API address. Release builds reject non-HTTPS API transport and contain no development login control.

Configure API_BASE_URL, OIDC_AUTHORIZE_URL, OIDC_TOKEN_URL and OIDC_CLIENT_ID through build settings. Configure languagelearning://oauth/callback in the Cognito native client. The login uses authorization code with PKCE and state, stores ID/refresh tokens only in Keychain, and sends an ID token to the backend configured for its audience. No client secret belongs in the app.

Local SQLite has explicit migrations, account-scoped cache/drafts/outbox and atomic assistance transitions. Sign out clears current account local state; queued requests retain stable IDs and a changed account cannot replay another account's queue. Downloading a receptive module reserves canonical attempts and caches all three items; offline scores are provisional until acknowledgement. Unsynchronized drafts are excluded from cache eviction. Recording is stopped on exit/interruption. Protected local unsent recordings remain until successful send, explicit deletion, or sign-out; Settings provides account-scoped deletion. Uploaded server audio has a separate after-processing/24-hour retention policy. No background local deletion deadline is promised.

Native build, VoiceOver, Dynamic Type, Bluetooth/headphone routes, permission denial, low storage, phone interruption, reconnect, two-device conflicts and complete critical journeys must be verified on macOS/device. Development content is labeled; missing approved audio remains unavailable, never synthesized as a passing listening test. Live Cognito/provider integration and distribution need configured external services.

For integrated UI tests, run the migrated demo backend and assessment worker on loopback port 8000 with PostgreSQL and `APP_ENV=test`, `AUTH_MODE=development`, `DEMO_CONTENT=true`, `AI_PROVIDER=mock`, `ENABLE_STRUCTURAL_AUDIO=true`. The last flag enables a guarded synthetic tone to check transport through the complete four-skill journey. Set `LL_UI_BACKEND=1` when invoking xcodebuild. The generated scheme forwards it to the test runner. Each test uses an isolated development subject and server-created cycles. Integrated journeys skip when this variable is unset. CI sets it for the connected suite. The connected UI test launch argument is Debug-only.

## Interface design and review

The connected app and Debug-only server-backed Starter practice use the same semantic light/dark
palette and reusable controls in `Sources/Design/Components.swift`. Today presents
an existing cycle or the planner's next review/new word first. The five native tabs
remain unchanged. Vocabulary filters open in a sheet; secondary settings and
curriculum coverage expand in place. Onboarding collects experience, skill choices,
and study time in three steps. Listening and reading keep the submission/next action
in a bottom safe-area inset. Chinese headings scale with Dynamic Type.

The connected **Starter practice** preview serves the same 50-entry package
through the development backend. For complete connected assessment and recovery
journeys, use the integration setup above.

`DesignTests` checks foreground/action contrast in light and dark appearances.
`IntegratedJourneys.testVocabularyFiltersAndDarkAppearanceNavigation` exercises the
filter sheet and empty search state, and saves screenshots of the five tabs in dark
appearance in the Xcode result bundle. Existing integration tests cover large text,
module preferences, assistance, recording interruption, and the starter package.

Before merging a visual change, run the native build/tests above and inspect on a
small iPhone and iPad: light/dark appearance, accessibility text sizes, Chinese IME,
keyboard dismissal, VoiceOver reading order/word selection, and offline/pending
assessment states. A Linux syntax check does not verify SwiftUI type checking,
rendering, audio routes, or device accessibility.
