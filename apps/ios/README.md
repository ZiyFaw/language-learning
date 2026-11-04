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
