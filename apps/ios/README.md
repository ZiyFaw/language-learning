# Native iOS application

Requires macOS, Xcode 16.4, iOS 18 simulator and XcodeGen 2.42.0. The compiler language mode is Swift 5; GRDB is pinned to 7.0.0 in project.yml. No Linux result verifies native compilation.

From repository root:

```sh
cd apps/ios
xcodegen generate
xcodebuild -project LanguageLearning.xcodeproj -scheme LanguageLearning -destination 'platform=iOS Simulator,name=iPhone 16' CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES DEVELOPMENT_TEAM='' test
```

Use ad-hoc simulator signing so Keychain-backed authentication tests exercise the real entitlement path without Apple distribution credentials. The CI workflow selects an installed iOS 18 iPhone dynamically and saves xcresult. For a physical device choose an Apple team and unique bundle identifier; microphone permission and audio routes require device testing.

Debug defaults to http://127.0.0.1:8000 and includes an explicitly labeled development account button. Start the backend with development authentication, then use learner-1. Device builds need a reachable development API address. Release builds reject non-HTTPS API transport and contain no development login control.

Configure API_BASE_URL, OIDC_AUTHORIZE_URL, OIDC_TOKEN_URL and OIDC_CLIENT_ID through build settings. Configure languagelearning://oauth/callback in the Cognito native client. The login uses authorization code with PKCE and state, stores ID/refresh tokens only in Keychain, and sends an ID token to the backend configured for its audience. No client secret belongs in the app.

Local SQLite has explicit migrations, account-scoped cache/drafts/outbox and atomic assistance transitions. Sign out clears current account local state; queued requests retain stable IDs and a changed account cannot replay another account's queue. Downloading a receptive module reserves canonical attempts and caches all three items; offline scores are provisional until acknowledgement. Unsynchronized drafts are excluded from cache eviction. Recording is stopped on exit/interruption. Protected local unsent recordings remain until successful send, explicit deletion, or sign-out; Settings provides account-scoped deletion. Uploaded server audio has a separate after-processing/24-hour retention policy. No background local deletion deadline is promised.

Native build, VoiceOver, Dynamic Type, Bluetooth/headphone routes, permission denial, low storage, phone interruption, reconnect, two-device conflicts and complete critical journeys must be verified on macOS/device. Development content is labeled; missing approved audio remains unavailable, never synthesized as a passing listening test. Live Cognito/provider integration and distribution need configured external services.

For integrated UI tests, run the migrated demo backend and assessment worker on loopback port 8000 with PostgreSQL and `APP_ENV=test`, `AUTH_MODE=development`, `DEMO_CONTENT=true`, `AI_PROVIDER=mock`, `ENABLE_STRUCTURAL_AUDIO=true`. The last flag enables a guarded synthetic tone for the complete four-skill transport journey; it is not Mandarin audio or language-quality evidence. Set `LL_UI_BACKEND=1` when invoking xcodebuild. The generated scheme forwards it to the test runner. Each test uses an isolated development subject and server-created cycles. Without this variable, integrated journeys are explicitly skipped and provide no acceptance evidence; CI sets it as required. The debug UI test launch argument never exists in a release configuration.

## Interface design and review

The shared app and Debug-only Starter practice use the same semantic light/dark
palette and reusable controls in `Sources/Design/Components.swift`. Today presents
an existing cycle or the planner's next review/new word first. The five native tabs
remain unchanged. Vocabulary filters open in a sheet; secondary settings and
curriculum coverage expand in place. Onboarding collects experience, skill choices,
and study time in three steps. Listening and reading keep the submission/next action
in a bottom safe-area inset. Chinese headings scale with Dynamic Type.

Use the existing development backend and **Starter practice** to review the four
exercise layouts with the checked-in 50-word package. Draft and quarantine labels
remain visible, and rehearsal never awards formal mastery. For complete assessment
and recovery journeys use the integration setup above.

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
