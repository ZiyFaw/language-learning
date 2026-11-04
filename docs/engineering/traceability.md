# Requirement-to-implementation traceability

Product requirements F01–F25 come from v1.1 §3; exact acceptance rows are in [acceptance-checklist.md](acceptance-checklist.md). Package source paths and status are in [board.md](board.md). E01–E08 are bounded evidence, not interchangeable quality claims.

Current integrated evidence is E01 at `d907289ee14271ea5ca96d91e2849e713d4eeac2` (246 passed, zero skips, 45.737 seconds; runtime implementation 0badeaa). Native run 41840732600 at 0badeaa passed the build, 27 unit tests and all 9 UI tests; browser E02 and populated local restore E07 passed. The full suite includes the representative-data 0001→0004→0008 upgrade regression, repeated head and backfill checks. The PR records the final-head CI and merge decision; every final-head job must pass before merge. Engineering evidence does not close live-service, human or pilot gates.

| Feature | Packages | Implementation | Validation and remaining gate |
|---|---|---|---|
| F01 | BACKEND-03, IOS-04, IOS-09 | Preferences and onboarding; services/api/app/service.py; SettingsProgress.swift | E01 server defaults/set revisions/all 16; E05 native passed |
| F02 | PLAN-03, IOS-09 | planning.py diagnostic estimates; DiagnosticScreen.swift | E01 no invented mastery; E05 passed |
| F03 | CATALOG-01, CONTENT-02, IOS-04 | catalog.py; lexicon search and TodayVocabulary.swift | E01 versioned sources/filter contracts; E05 passed |
| F04 | CATALOG-01, IOS-04 | Sense/usage/pronunciation schema; vocabulary skill detail | E01 distinct senses/coverage; E05 passed |
| F05 | CORE-02, PLAN-01 | FSRS bridge, budget-aware planning, immutable plan scope | E01 deterministic time/history/reactivation; E05 passed |
| F06 | CORE-04, IOS-04 | Introduction endpoint/card and exposure records | E01 exposure-only integration; E05 passed |
| F07 | CONTENT-02, CORE-04, IOS-05 | ComprehensionScreen.swift, audio coordinator, nine-answer assessment | E01 server; E05 test-tone journey passed on recorded source; current integrated run passed; B04/B05 Mandarin/audio quality |
| F08 | CONTENT-02, CORE-04, IOS-06 | Visible passage/question flow and canonical responses | E01 server; E05 native; B04 reviewed comprehension quality |
| F09 | CONTENT-02, IOS-05, IOS-06 | UTF16 selection, vocabulary queue, replacement and dedup | E01 Unicode/replacement/queue; E05 native passed |
| F10 | AI-03, AI-06, IOS-07 | Turn ledger, correction controls, three-success close, audio workflow | E01 mocked orchestration; E05 native; B03/B04 live quality |
| F11 | AI-04, AI-07, IOS-08 | Durable first-writing submission/revision worker, two-axis rubric | E01 evidence/worker tests; E05 native; B03/B04 live grader |
| F12 | CORE-01..04, IOS-09 | Exact scoped scores, scheduler, disabled-history preservation | E01 all scopes/boundaries; E05 native display |
| F13 | PLAN-02, CONTENT-02 | Context selection and served/consumed/assessed distinctions | E01 exposure and maintenance tests |
| F14 | AI-08, IOS-10 | Free conversation context, intensity incl off, independent termination | E01 mock-mode separation; E05 native; B03 real provider |
| F15 | CORE-03, PLAN-02, IOS-09 | Per-sense/skill, selected/all-four, frequency and HSK reporting | E01 backend coverage; E05 native |
| F16 | SYNC-01, IOS-02 | Canonical operation ledger plus GRDB drafts/outbox/account isolation | E01 PostgreSQL conflicts; E05 persistence/restart |
| F17 | IOS-11 | Checksummed bundle/media cache, offline responses, pending writing | Native implementation; E05 LocalStore restart, outbox and account-isolation tests passed; physical network/device checks B05 |
| F18 | IOS-03, QA-01 | Dynamic Type/VoiceOver labels and selectable-span alternatives | E05 large-type test passed on recorded source; current integrated run passed; B05 physical assistive technology |
| F19 | BACKEND-03, PRIVACY-01, QA-02 | OIDC/Keychain/consent/export/deletion/retention | E01 PostgreSQL expiry/correction/receipt/support/concurrency regressions and E08 versioned repeated erasure passed; E05 native passed; B03 real identity/storage/provider/backups and B05 devices |
| F20 | CONTENT-01..03, ADMIN-01 | Import/generation/validation/human review/publish/withdraw controls | E01 publication and jobs; E02 admin; B04 actual qualified approval |
| F21 | ADMIN-02, AI-07 | Dispute, retained evidence and audited invalidation/replay | E01 correction tests; E02 admin; B03 live regrade |
| F22 | IOS-09 | Opt-in local timezone/quiet-hours reminders from acknowledged due state | E01 policy tests; E05 paused-reminder policy units passed; B05 actual device notification delivery |
| F23 | CATALOG-01, CONTRACT | Language-pack interfaces plus Mandarin and structural second adapter | E01 no whitespace/HSK assumption tests |
| F24 | Deferred | Handwriting/pronunciation/exam modes | No core completion dependency |
| F25 | Deferred | Subscriptions/billing/commercial features | No purchase or billing implementation required |
