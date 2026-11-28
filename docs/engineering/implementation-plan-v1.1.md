**Implementation plan · Version 1.1 · 4 November 2026**

Implement the app in a new **private monorepo owned by ZiyFaw**, provisionally named `ZiyFaw/language-learning`. The repository will contain the native iOS app, backend, learning engine, content tooling, admin interface, infrastructure, and engineering documentation.

The delivery strategy is to establish shared contracts, build independently testable components in parallel, integrate a complete four-skill loop using deterministic mocks, and then validate real AI services and reviewed content before a private learning pilot.

The product baseline is the [Chinese Learning App Product and System Design](https://chatgpt.com/space/page_63fd7472194c819183b5c0473e283f09). This plan translates that specification into executable work packages, dependency gates, repository practices, and a multi-agent operating model.

The connected GitHub identity is confirmed as ZiyFaw. The proposed repository did not resolve through the connected GitHub API; this does not prove name availability or creation permissions. Repository creation is the first implementation task. This planning deliverable does not create the repository, deploy services, or generate language-learning content.

# 1 Implementation scope and governing decisions

## First implementation target

The first engineering target is a complete, resumable application loop:

**Select vocabulary sense → introduction → enabled modules in listening, reading, speaking, writing order → scoped score → schedule enabled skills → synchronize.**

The same foundation must support personal activation of each of the four modules, multiple senses, per-skill evidence, frequency-led introduction, versioned HSK mappings, flagging and vocabulary collection, mastered-word reuse, free conversation, and administrative content review.

Build the app with native SwiftUI, local SQLite through GRDB, a Python/FastAPI backend, PostgreSQL, durable background jobs, object storage, and replaceable AI adapters. Use the stack in the product specification unless a documented technical spike demonstrates a concrete reason to change it.

The first complete loop uses structural fixtures and deterministic service doubles. Real vocabulary lists, sentences, passages, questions, and audio assets remain a later content workstream. No agent should populate a language curriculum simply to make a screen look complete.

## Policies to encode before feature development

Record the following in a versioned learning-policy configuration and architecture decision records:

| Policy | Initial implementation |
| --- | --- |
| Learning unit | Learner × lexical sense × skill |
| Module activation | Independent per-learner and learning-language toggles; all four on initially; an empty selection pauses structured practice |
| First-cycle ordering | Introduction, then only the cycle’s required modules in listening, reading, speaking, writing order |
| Comprehension requirements | Three items and three questions per item in each enabled receptive module |
| Speaking completion | Three independent successful opportunities; corrected and assisted opportunities remain failures |
| Speaking score | Successes divided by max of three and total assessable opportunities |
| Writing score | Two dimensions, each 0–2; normalize their sum by four |
| Overall result | Equal average of the cycle snapshot’s required modules; only missing required modules block finalization; display the scope |
| Review bands | Below 50% short; 50–70% inclusive medium; above 70% and below 100% long |
| Mastery | Exact valid 100% applies only to assessed sense-skill objectives; all-four-skill mastery requires valid evidence in all four |
| Mastery maintenance | Contextual reuse by default; dedicated delayed checks are an optional policy |
| Weak-skill safeguard | Early targeted remediation for an assessed enabled module below 50% or assessed writing usage scored zero |
| Technical uncertainty | Pending or excluded evidence, never an invented learner failure |
| Repeated attempts | Preserve committed first-attempt results; revisions and assisted retries are separate |
| Preference changes | New cycles use current settings; existing cycles keep their immutable module snapshot and results |
| Review application | One canonical update per assessed sense-skill episode; disabled skills retain history and due dates outside active plans |
| AI authority | Structured evidence only; deterministic application code owns scores and transitions |

These are the working defaults inherited from the specification, including its explicit proposed additions. A later policy change requires a new version, boundary tests, and a decision about existing attempts. Do not silently change semantics in an individual feature branch.

## Personal module activation

Implement Settings → Practice modules with four independent switches. Persist enabled_modules and a preference revision per learner and learning language. These are user preferences, separate from deployment feature flags. All four start enabled; selecting none pauses structured planning and its reminders without disabling free conversation or dictionary audio.

A new cycle copies the preference revision and immutable required_modules set. Score only that set, with equal weights and an explicit score_scope. Changing settings does not remove an unsuccessful module from an existing cycle or rewrite its denominator. A learner resuming a mismatched cycle can continue its original requirements or stop it as incomplete and begin a new plan; preserve committed attempts either way.

Suppress disabled skills from new exercise allocation, review workload, and notifications while retaining their evidence and due state. On reactivation, restore overdue or unassessed work within the time budget. Mastery in selected skills must remain distinguishable from mastery across all four.

Implement this requirement through the existing CONTRACT, BACKEND-03, CORE, IOS-04, PLAN-01, IOS-09, SYNC-01, and QA packages. The shared fields and lifecycle rules must merge before agents independently implement settings UI, planning filters, scoring, and synchronization.

## Completion levels

Distinguish three deliverables:

1. **Foundation complete:** contracts, domain rules, infrastructure, and the all-enabled loop and selected-module variants function with structural fixtures.

2. **Private pilot ready:** approved pilot content and validated real AI integrations support actual learning.

3. **Public release ready:** retention evidence, privacy, operational recovery, accessibility, and support meet release gates.

A passing mock demonstration is not a successful learning pilot.

# 2 Private GitHub repository setup

## Repository identity and settings

Use `language-learning` as the initial engineering repository name; a product brand can be selected later. Create it directly under ZiyFaw, explicitly private, with `main` as the default branch.

The bootstrap task must:

1. Recheck the authenticated account and whether the repository exists.

2. If it exists, inspect ownership, visibility, and contents before using it; never overwrite or change its visibility automatically.

3. If absent and creation is authorized, create the private repository.

4. Verify the returned owner, repository ID, and private visibility.

5. Create the initial scaffold and documentation commit.

6. Configure CI, pull request templates, issue templates, and supported branch protections.

7. Restrict installed app access to this repository where practical.

An illustrative future creation command is:

```bash
gh repo create ZiyFaw/language-learning --private --description "Vocabulary-centered language learning across listening, reading, speaking, and writing" --add-readme --clone
```

The bootstrap script must be restartable and inspect existing state before attempting creation. GitHub supports creating repositories under a personal account through its interface or CLI. [GitHub repository creation documentation](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)

Do not select an open-source license by default. Keep project source private and record third-party license obligations separately in `THIRD_PARTY_NOTICES.md`.

## Repository controls

Configure pull-request-based changes to `main`, required successful checks, conversation resolution, and protection against force pushes and branch deletion where available. Prefer squash merges and remove merged feature branches.

GitHub’s documented private-repository branch protection availability depends on the account plan. Confirm entitlement before treating these protections as enforced. If unavailable, retain private visibility, CI, and a documented owner-controlled merge process; record the enforcement gap rather than making the repository public. [GitHub protected branch documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

All coding agents may authenticate through the same GitHub identity. Their separate reviews do not become independent GitHub approvals. Do not configure a required reviewer arrangement that makes the sole owner’s pull requests impossible to merge. Use an actual eligible collaborator when formal approval is required; otherwise rely on required checks and an explicit owner review workflow.

Use `CODEOWNERS` for actual GitHub users with access, initially ZiyFaw, and `docs/engineering/ownership.md` for logical agent roles. Agent labels are not GitHub usernames.

## GitHub work tracking

Create milestones matching the stages below and issues for the work packages. Use stable package IDs such as `CORE-01` in issue titles; actual issue numbers are assigned at creation.

Recommended labels are `area:ios`, `area:backend`, `area:learning`, `area:content`, `area:ai`, `area:platform`, `type:feature`, `type:bug`, `type:spike`, `blocked`, `contract-change`, and `migration`.

Every issue contains scope, exclusions, dependencies, permitted paths, contract version, acceptance criteria, test commands, and an estimate. Track states as Backlog, Ready, In progress, In review, Blocked, and Done. If a GitHub Project is unavailable, milestones and issue labels are sufficient.

Do not label an issue Ready until its required contracts are merged and accessible. An agent can explore a blocked task, but cannot claim integration completion against an invented interface.

# 3 Repository structure and component boundaries

```text
.github/
  workflows/
  ISSUE_TEMPLATE/
  PULL_REQUEST_TEMPLATE.md
  CODEOWNERS
AGENTS.md
README.md
CONTRIBUTING.md
SECURITY.md
THIRD_PARTY_NOTICES.md
Makefile
compose.yaml
.env.example
.tool-versions
apps/
  ios/
    App/
    Packages/
      AppCore/
      DesignSystem/
      APIClient/
      LocalStore/
      Audio/
      Features/
        Onboarding/
        Today/
        Vocabulary/
        Listening/
        Reading/
        Speaking/
        Writing/
        FreePractice/
        Progress/
        Settings/
    Tests/
  admin/
services/
  api/
    app/modules/
      identity/
      catalog/
      content/
      learning/
      conversations/
      sync/
      reporting/
      administration/
    migrations/
    tests/
  workers/
    jobs/
    tests/
packages/
  contracts/
  learning/
  language_packs/
  ai_adapters/
contracts/
  openapi/
  schemas/
  fixtures/
content/
  validators/
  manifests/
evals/
  harness/
  rubrics/
  manifests/
tests/
  integration/
  system/
infra/
  terraform/
  environments/
scripts/
docs/
  product/
  architecture/
  decisions/
  engineering/
  runbooks/
  releases/
```

The tree is a responsibility map, not an instruction to create empty abstractions without a purpose. Each package needs a small public interface, an owner, and tests before another component depends on it.

## Sources of truth

Pydantic wire-contract definitions in `packages/contracts`, together with registered FastAPI route metadata, produce the versioned OpenAPI artifact. CI regenerates that artifact and rejects drift. JSON Schema and Swift transport types are derived outputs. Agents must not hand-edit generated files.

Pure scoring, mastery, scheduling, and planning policies live in `packages/learning`. Database repositories and API handlers call those policies; they do not maintain separate copies of the rules. The iOS client can display provisional calculations from tested contract vectors, but the backend commits canonical results.

PostgreSQL owns durable learner state. SQLite owns local drafts, downloaded versions, unfinished activities, and operations awaiting acknowledgement. The content release manifest identifies immutable assets in object storage. Audio and large datasets do not belong in Git history.

Copy the product specification and this implementation plan into `docs/product` and `docs/engineering` during bootstrap, with links and version dates. Once development begins, repository copies become the versioned implementation baseline; update them through pull requests when decisions change.

## Shared files requiring coordination

Only the assigned owner may merge changes to root dependency locks, shared contracts, generated clients, the iOS application composition root, Xcode project configuration, Alembic migration history, Terraform state configuration, and global CI workflows.

Other agents propose these changes in a small prerequisite pull request or provide a requested patch to the owner. This prevents several individually reasonable feature branches from producing incompatible project configurations.

# 4 Contract stage and integration gates

The contract stage is the prerequisite for broad parallel implementation. Freeze a useful first version, not every future field.

## Contract package

Define these contracts before starting feature branches:

| Contract | Required contents |
| --- | --- |
| Identity and preferences | Learner ID, locale, time zone, script, question language, enabled_modules, preference revision, consent version |
| Lexicon | Stable entry and sense IDs, forms, pronunciations, usage patterns, frequency and HSK editions |
| Content | Immutable asset and family IDs, target roles, token spans, question keys, audio references |
| Learning cycle | Immutable required_modules, preference revision, ordered module requirements, completion state, score_scope |
| Attempt | Episode and item IDs, observations, assistance flags, terminal reason, revision |
| Assessment | Rubric and model versions, evidence spans, validity, normalized component scores, assessed module scope |
| Progress | Sense-skill state, selected-skill and all-four coverage, activation state, next action, scheduler version |
| Conversation | Session ID, opportunity ID, turn sequence, outcome, success count, terminal state |
| Sync | Operation ID, payload hash, base revision, acknowledgement, change cursor |
| Job | Job ID, lifecycle state, retry policy, result reference, terminal error |
| Errors | Stable code, retryability, human-readable message, correlation ID |

Use UTC timestamps with explicit offsets on the wire; retain the user’s time zone for scheduling and reminders. Define exact score components rather than relying on floating-point display values. Version enums so older apps can handle unknown values safely.

Specify UTF-16 offsets against an immutable text version for selection APIs, alongside stable token IDs. Test cross-language conversion with non-lesson Unicode fixtures.

Specify assistance transitions, pause versus voluntary end, cancellation, idempotency conflicts, stale revisions, and provider uncertainty as first-class API behavior. A successful HTTP request is not equivalent to a completed learning activity. Distinguish an omitted enabled_modules update, which preserves the current choice, from an explicit empty set, which pauses structured practice. Seed only new or unconfigured profiles with all four enabled. Use a revision check for the complete module set; existing cycles retain their snapshots when a later preference revision arrives.

## Contract deliverables

The contract pull request includes initial schemas, OpenAPI, generated client configuration, structural request/response fixtures, state-transition tables, scoring vectors, and a compatibility policy. Fixtures use opaque IDs and placeholder strings rather than Chinese teaching content.

The required gates are:

- **G0 Repository ready:** private owner verified; scaffold and basic CI pass.

- **G1 Contracts ready:** schemas, module-selection and snapshot semantics, policy defaults, fixture vectors, and ownership are merged.

- **G2 Components ready:** independent foundations pass their local and contract tests.

- **G3 Mock loop ready:** iOS and backend complete and recover both all-enabled and selected-module cycles with deterministic adapters.

- **G4 Real services ready:** voice and writing integrations pass reviewed evaluation and operational checks.

- **G5 Pilot ready:** approved content, privacy, sync, accessibility, and support gates pass.

- **G6 Release ready:** pilot evidence, recovery drills, and distribution checks pass.

Only G0 and G1 must be completed before the main implementation fan-out. Independent planning, evaluation design, and licensed-source investigation can begin earlier.

# 5 Staged work packages

Each package below should become one issue or, if it exceeds roughly two focused engineering days, a small parent issue with independently testable children. The package owner remains accountable for its acceptance gate. Dependencies refer to merged, passing packages; a downstream agent can develop against an approved mock before every dependency is integrated, but cannot mark the package Done.

## Stage 0 Repository and developer bootstrap

**Outcome:** a private repository that another agent can clone, understand, and check without production credentials.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| REPO-01 | Create or safely reconcile the private ZiyFaw repository and record its immutable ID | None | Owner and private visibility verified; no existing contents overwritten |
| REPO-02 | Add source documents, ownership map, AGENTS.md, folder scaffold, contribution guide, issue templates, and local task commands | REPO-01 | New contributor can locate architecture, task ownership, and setup instructions |
| REPO-03 | Add minimal Linux and macOS CI, PR template, supported repository controls, milestones, and package issues | REPO-02 | A trivial PR runs checks; protection and reviewer limitations are documented |

Use one bootstrap owner until the first common commit exists. Do not start several agents creating competing repository roots, dependency managers, or Xcode projects.

**Gate G0:** the repository is private and the baseline is green.

## Stage 1 Shared contracts and learning policy

**Outcome:** every implementation lane has a stable interface and executable examples of policy behavior.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| CONTRACT-01 | Define domain identifiers, module activation, immutable cycle scope, learning-policy configuration, score components, state transitions, and persistence invariants | REPO-02 | Boundary cases, all 16 module selections, and disabled versus pending or failed states are unambiguous |
| CONTRACT-02 | Define API operations, wire types, errors, idempotency, job and conversation protocols, and content schemas | CONTRACT-01 | Every first-cycle action and revision-checked module preference update has a request, response, and failure contract |
| CONTRACT-03 | Generate OpenAPI and Swift transport baseline; add structural fixtures, compatibility checks, and shared scoring vectors | CONTRACT-02, REPO-03 | Python and Swift decode the same fixtures; schema drift fails CI |

Include ADRs for the monorepo, native iOS, modular backend, canonical scoring authority, sense-skill tracking, content versioning, identity, and privacy defaults. Resolve implementation choices using the specification’s defaults rather than leaving every ticket blocked on product clarification.

**Gate G1:** review the interfaces together and merge one compatible baseline before distributing feature work.

## Stage 2 Parallel component foundations

**Outcome:** independently tested building blocks, with adapters that allow each lane to proceed without live providers or a real content bank.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| BACKEND-01 | FastAPI runtime, configuration validation, health checks, structured errors, request IDs, and test harness | CONTRACT-03 | Service starts locally; bad configuration fails clearly; contract tests pass |
| BACKEND-02 | PostgreSQL repositories, transaction boundaries, migration runner, learner and attempt storage, and event outbox | CONTRACT-01, BACKEND-01 | Fresh install and upgrade pass; unique constraints reject duplicate effects |
| BACKEND-03 | Managed identity adapter, development identity stub, authorization, versioned module preferences, and consent records | BACKEND-02 | Cross-user access fails; module toggles persist atomically without resetting history; stub cannot start in production mode |
| CORE-01 | Pure scoring over immutable module scope and terminal-result rules | CONTRACT-03 | Exact threshold vectors, speaking arithmetic, all 15 nonempty subsets, and the no-score empty state pass |
| CORE-02 | Versioned scheduler interface, pinned FSRS adapter, rating bridge, and deterministic clock | CORE-01 | Same evidence and policy reproduce the same interval; uncertain or disabled-unassessed modules do not create review events |
| CORE-03 | Sense-skill mastery, entry coverage, lapse reopening, and exposure versus assessment rules | CORE-01 | One sense or skill cannot improperly grant mastery to another; selected-skill mastery cannot imply all-four mastery |
| IOS-01 | SwiftUI app shell, navigation, design system, dependency injection, and feature package boundaries | CONTRACT-03 | Simulator build and basic navigation tests pass |
| IOS-02 | Typed API adapter, Keychain integration, GRDB migrations, versioned preference cache, drafts, and local operation outbox | IOS-01 | Local restart preserves state; client interprets pending and conflict responses |
| IOS-03 | Audio coordinator and accessible text-selection component | IOS-01 | Recording and playback states are explicit; Unicode selection and interruptions are tested |
| CATALOG-01 | Lexeme, sense, pattern, frequency-edition, HSK-edition, and language-pack repositories | BACKEND-02, CONTRACT-03 | Stable IDs survive reordered ranks and alternate forms; unmapped levels work |
| CONTENT-01 | Content schemas, token annotations, asset-family rules, validators, and structural fixture loader | CONTRACT-03 | Invalid targets, offsets, question references, and missing versions are rejected |
| AI-01 | Recognition, tutor, synthesis, and grading interfaces with deterministic doubles | CONTRACT-03 | Simulated success, correction, uncertainty, timeout, and malformed results are reproducible |
| AI-02 | Evaluation harness, rubric schemas, version manifests, and metric calculations | AI-01 | Harness measures agreement, false acceptance, abstention, and latency on structural outcomes |
| OPS-01 | Reproducible backend container, local service stack, task runner, pinned toolchains, and environment checks | REPO-02 | Documented clean setup runs without paid credentials |
| OPS-02 | Terraform modules and validation for network, database, storage, queues, IAM, and runtime | CONTRACT-03, REPO-03 | Validate and plan paths work; configuration separates staging and production |

Database additions from catalog and future modules must go through the migration owner even though model implementation can proceed in parallel. OPS-02 produces reviewable infrastructure code before any paid environment is provisioned.

**Gate G2:** interfaces compose successfully and all component checks pass. Full learner flows are not yet claimed.

## Stage 3 Complete the four skill loop with mocks

**Outcome:** the iOS app runs an entire cycle against the backend, with durable state and deterministic AI outcomes.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| CONTENT-02 | Approved-asset lookup, manifest delivery, eligibility for required modules, vocabulary queue resolution, and replacement selection | CATALOG-01, CONTENT-01, BACKEND-03 | Withdrawn, seen, or ineligible assets are excluded; selected spans deduplicate correctly |
| CORE-04 | Cycle and exercise APIs with immutable module snapshots, assistance transitions, answer submission, scoped finalization, review commits, and resumable orchestration | BACKEND-03, CORE-02, CORE-03, CONTENT-02 | Required modules alone determine completion; absent modules create no assessment jobs; preference changes cannot erase failures; commits are idempotent |
| AI-03 | Guided conversation orchestrator with mock providers and opportunity ledger | AI-01, CORE-04 | Three successes close once; corrections persist; interruption does not invent failure |
| AI-04 | Durable writing-assessment worker with structured mock output and revision tracking | AI-01, CORE-04 | Timeout remains pending; duplicate jobs cannot grade twice |
| IOS-04 | Onboarding, personal module toggles in Settings, preferences, vocabulary detail, introduction, and initial Today flow | IOS-02, CORE-04 | All-four defaults, any selected subset, empty-selection guidance, and mismatched-cycle resume choices work |
| IOS-05 | Listening, questions, replay, assistance warning, transcript selection, and replacement UI | IOS-02, IOS-03, CORE-04 | Cancel preserves item; reveal then return replaces it; submitted scores remain intact |
| IOS-06 | Reading, comprehension, assisted lookup, and collection queue UI | IOS-02, IOS-03, CORE-04 | Reading remains readable while answering; collected spans map to the intended entry |
| IOS-07 | Guided speaking UI, push-to-talk, opportunity feedback, pause, and early end | IOS-03, AI-03 | Two successes then early end cannot show goal completion or 100% |
| IOS-08 | Writing editor, draft recovery, pending assessment, rubric feedback, and separate revision | IOS-02, AI-04 | Both dimensions display correctly; revisions cannot overwrite first evidence |
| INTEGRATE-01 | Connect the complete app flow and exercise interruption, retry, scoring, and resume end to end | IOS-04, IOS-05, IOS-06, IOS-07, IOS-08 | All-enabled and subset mock cycles persist one correctly scoped result; disabling a module cannot rewrite an active cycle |

IOS-05 and IOS-06 can be separate agent assignments after the shared selection and question components are stable. IOS-07 and IOS-08 can also proceed independently. The application composition root remains owned by the iOS lead; feature agents deliver module interfaces and wiring requests.

Use placeholder payloads and synthetic outcome sequences. A playable test tone may validate the audio engine later; it is not a Mandarin listening lesson and must never enter published content.

**Gate G3:** run a documented demonstration covering an all-enabled cycle, a selected-module cycle, the empty-selection paused state, a mid-cycle preference change, a low-score cycle, flag-and-replace, speaking correction, provider timeout, and application restart. No live AI or curriculum quality claim is made at this gate.

## Stage 4 Adaptive learning and real service integration

**Outcome:** the loop becomes personalized, and real provider behavior is evaluated independently from deterministic application logic.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| PLAN-01 | Daily planner filtered by enabled skills, due review, reactivation backlog, time budgets, prerequisites, and frequency-based introduction | CORE-04, CORE-02, CONTENT-02 | Only enabled-skill backlog limits new work; none enabled yields no cycle; reactivation preserves due state; a rare word does not move the frequency frontier |
| PLAN-02 | Context coverage, mastered-word selection preferences, exposure recording, and relearning requests | PLAN-01, CORE-03 | Supporting exposure cannot count as mastery; neglected entries are observable |
| AI-05 | Provider benchmark and real adapters with credentials isolated to staging | AI-02, OPS-03 | Documented selection compares Mandarin quality, latency, cost, region, and retention |
| AI-06 | Real guided voice path, vocabulary-level checks, synthesis, recognition uncertainty, and recovery | AI-03, AI-05, IOS-07 | Assessed turns are attributable and vocabulary constraints are enforced or explicitly scaffolded |
| AI-07 | Real writing grader, evidence verification, abstention, and re-evaluation flow | AI-04, AI-05, IOS-08 | Real structured results follow the two-axis rubric; unsupported evidence abstains |
| AI-08 | Free-conversation orchestration using recent practice and optional interests | AI-06, PLAN-01, PLAN-02 | Proactive topics work; unstructured use does not automatically grant mastery |
| PLAN-03 | Starting-level diagnostic, self-reported knowledge, and prerequisite recommendations | PLAN-01, CONTENT-02 | Diagnostic uses enabled modalities, never invents mastery in disabled skills, and allows starting from zero |
| IOS-09 | Complete Today planning, diagnostic UI, scoped progress and mastery, inactive-skill history, frequency and HSK coverage, and enabled-skill reminders | IOS-04, PLAN-01, PLAN-02, PLAN-03 | Settings, result scope, next actions, and reminders agree with backend evidence and current module selection |
| IOS-10 | Free-practice UI, correction preferences, end control, summary, and queue additions | IOS-07, AI-08 | Free conversation uses its own completion policy and recoverable states |
| ADMIN-01 | Editorial interface, role-based access, asset review, publication, withdrawal, and audit trail | CONTENT-02, BACKEND-03 | Only approved immutable versions publish; unauthorized operators cannot publish |
| ADMIN-02 | Assessment disputes, retained-evidence inspection, regrading, and audited progress correction | ADMIN-01, AI-07, CORE-04 | A corrected grade replays affected progress once and preserves the correction history |
| CONTENT-03 | Future generation-job interfaces, publication quality reports, inventory coverage, and content defect handling | CONTENT-01, ADMIN-01 | Pipeline remains disabled without an approved content job; defective assets can be quarantined |

The provider benchmark may use separately authorized or licensed evaluation material when this implementation stage begins. Its dataset is distinct from production lessons and remains subject to provenance and privacy controls. Do not start generating it while completing this plan.

**Gate G4:** real voice and writing meet the evaluation thresholds recorded in the specification or a reviewed replacement ADR. If they do not, keep the system in a mock/internal mode; do not relax the rubric merely to pass.

## Stage 5 Continuity privacy and operational hardening

**Outcome:** the system behaves correctly across interruptions, multiple devices, delayed assessments, and operational failures.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| SYNC-01 | Canonical sync protocol, atomic preference-set revision conflicts, operation deduplication, device conflicts, and review-history replay | CORE-04, BACKEND-02, IOS-02 | Duplicate or late operations cannot double-count a review or rewrite cycle scope; concurrent toggles cannot silently union selections |
| IOS-11 | Download manager, checksummed cache, offline reading/listening, pending writing, and conflict recovery | SYNC-01, IOS-05, IOS-06, IOS-08 | Offline work survives restart and reconciles once; unsynced drafts are not evicted |
| PRIVACY-01 | Retention jobs, raw audio cleanup, consent enforcement, export, deletion, and support access controls | BACKEND-03, AI-06, AI-07, ADMIN-02 | Data lifecycle works across database, storage, queues, telemetry, and provider paths |
| QA-01 | Cross-feature UI tests across all module selections, accessibility, audio routes, preference changes, concurrency, and failure injection | INTEGRATE-01, IOS-09, IOS-10, IOS-11 | Critical workflows, all 16 selections, preserved history, and cross-device settings pass on supported devices |
| OPS-03 | Provision staging, deploy immutable artifacts, add telemetry and budgets, exercise queue recovery and database restoration | OPS-02, BACKEND-03, AI-04 | Staging is reproducible; restore and rollback evidence is recorded |
| QA-02 | Load, security, tenancy, authorization, deletion, and retention verification | OPS-03, SYNC-01, PRIVACY-01, QA-01 | Defined service targets and negative tests pass; serious defects are resolved |

The early form of these controls belongs in each feature; this stage verifies their behavior together. Privacy and idempotency are not patches added after all business logic is complete.

## Stage 6 Reviewed curriculum and private pilot

**Outcome:** the software can support actual learners with an approved, bounded curriculum.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| DATA-01 | Choose licensed frequency and lexical sources, map a selected HSK edition, and import a small curriculum slice with provenance | CATALOG-01, CONTENT-01 | Data rights and mappings are documented; reruns preserve stable IDs |
| DATA-02 | Create and review the pilot content inventory through the controlled pipeline | DATA-01, CONTENT-03 | Every pilot target has approved sense coverage and sufficient replacements |
| EVAL-01 | Assemble held-out reviewed assessment material and complete Mandarin grading, speech, and subgroup evaluation | AI-06, AI-07, AI-02 | Quality thresholds pass with uncertainty reporting; failures have remediation |
| PILOT-01 | Run a multi-week private learning pilot, monitor support, and tune workload and scheduling | DATA-02, EVAL-01, QA-02, RELEASE-01 | Delayed transfer and retention evidence, workload, and incidents support the release decision |

DATA-01 source investigation can start during Stage 1, and DATA-02 production can run alongside software hardening once the publication pipeline exists. They are listed here because they are release dependencies, not because all content work must wait until this point.

Initially target approximately 100 lexical entries with selected common senses. The editorial owner sets the actual pilot size based on approved inventory and replacement coverage. Do not create a nominal 100-entry catalog that only contains enough material for a few complete cycles.

**Gate G5:** all required privacy, quality, content, accessibility, and reliability checks pass before recruiting ordinary pilot learners. Use internal tests while any gate remains open.

## Stage 7 Distribution and release

**Outcome:** reproducible distribution with monitored operations and a clear rollback path.

| ID | Work | Dependencies | Acceptance |
| --- | --- | --- | --- |
| RELEASE-01 | TestFlight signing, build automation, privacy disclosures, account deletion verification, support material, and release checklist | QA-02, EVAL-01, DATA-02 | Pilot build is installable and fully explains its data processing and limitations |
| RELEASE-02 | Production readiness, release-candidate checks, staged rollout, incident ownership, and pilot-informed policy freeze | PILOT-01, RELEASE-01 | Gate G6 passes; release is versioned and recoverable |

Release tooling and signing preparation may start earlier. Public distribution follows the pilot; approval for deployment or publishing is handled at execution time through the chosen release process.

Expansion to 3,000 or 5,000 entries, handwriting, dedicated pronunciation grading, additional languages, and full-duplex speech are subsequent milestones. They must not delay the first complete four-skill pilot unless the pilot proves a missing capability essential.

# 6 Parallel implementation by multiple agents

## Recommended team arrangement

Use **one coordinator and up to six implementation agents**. This is a concurrency ceiling for useful ownership, not a requirement to keep every agent busy. Fewer agents should follow the same dependency graph and combine roles.

| Role | Primary ownership | Initial work |
| --- | --- | --- |
| Coordinator | Shared contracts, policy decisions, assignment board, dependency checks, integration and merge order | REPO and CONTRACT packages, then integration gates |
| Backend agent | API runtime, identity, persistence, synchronization backend, migration coordination | BACKEND packages |
| Learning agent | Pure learning rules, cycle orchestration, planner, progress projections | CORE and PLAN packages |
| iOS agent | App shell, local storage, shared audio and selection, feature composition | IOS-01 through IOS-03, then assigned features |
| Content agent | Catalog, content validation, selection, admin, and editorial tooling | CATALOG, CONTENT, ADMIN packages |
| AI agent | Provider interfaces, orchestration, grading, free conversation, and evaluation harness | AI packages |
| Delivery and quality agent | Local tooling, CI, infrastructure, staging, system tests, observability, and recovery | OPS and QA packages |

Human responsibilities remain distinct: a Mandarin reviewer validates language judgments and content, and the product owner chooses release policies and resolves material tradeoffs. Agents can prepare evidence but cannot replace these judgments with mutual agreement.

The coordinator can implement small prerequisite work but should not own a large feature at the same time as six active integration streams. That creates a review bottleneck.

## Parallel waves and their barriers

| Wave | Work that can proceed together | Required synchronization |
| --- | --- | --- |
| A Bootstrap | Repository bootstrap; independent source and provider research | One canonical repository and first commit before code branches diverge |
| B Contracts | Coordinator writes contracts; agents review their interfaces and prepare test plans | Merge CONTRACT-03, including module-selection fields, cycle snapshots, and score scopes, before broad implementation |
| C Foundations | Backend, learning rules, iOS shell, content validators, AI mocks, and tooling | G2 verifies compatible component behavior |
| D Exercise construction | Separate Settings and exercise packages against frozen module-selection fixtures; content-serving implementation; cycle APIs; mock conversation and writing workers | CONTENT-02 precedes CORE-04 integration; CORE-04 precedes AI-03 and AI-04 completion |
| E Mock integration | Finished features integrate incrementally; planner, admin, staging, and sync work can continue | G3 requires all four implementations plus all-enabled, subset, and paused-mode integration |
| F Live capability and hardening | Real provider work, held-out evaluation, adaptive planner, free practice, offline sync, privacy, and reviewed content | Staging precedes live benchmarks; evaluator sign-off follows integrated real providers |
| G Pilot preparation | Content review, accessibility, load testing, signing, support, and restoration | G5 is a joint gate; one missing workstream blocks ordinary pilot recruitment |
| H Pilot and release | Pilot observation alongside bounded defect fixes and release preparation | Retention evidence and G6 precede public release |

The numbered stages organize deliverables; the package dependencies determine actual order. OPS-03 staging can start as soon as its dependencies finish, even though its full operational acceptance sits in Stage 5. EVAL-01 preparation can begin with AI-02; final evaluation waits for AI-06 and AI-07. RELEASE-01 signing work starts early enough to avoid blocking the pilot.

A consumer may implement a screen against CONTRACT-03 fixtures while its backend is in progress. That is useful parallel development. Its issue remains open until the real dependency is integrated and the end-to-end checks pass. For module activation, the coordinator owns the selection contract; backend, learning, iOS, and quality agents can implement persistence, filtering and scoring, toggles, and combination tests in parallel after that contract merges. Feature agents must use the cycle’s required_modules rather than treating navigation order as a fixed four-step requirement.

## Practical reassignment after the foundation

Once BACKEND-01 through BACKEND-03 are merged, that agent can either continue sync work or take an isolated iOS feature if a macOS build environment is available. A useful peak arrangement during exercise construction is:

- One agent on learning orchestration and review state.

- One agent on content delivery and administration.

- One agent on listening, introduction, and Today.

- One agent on reading and writing UI.

- One agent on speaking orchestration and speaking UI.

- One agent on CI, staging, integration tests, and recovery.

- The coordinator on contracts, migration ordering, and integration.

Reassign ownership explicitly before switching. Do not have the former and new owners simultaneously editing the same package. If an AI or iOS task needs more capacity, reduce another active stream instead of opening additional overlapping branches.

## Dependency overview

```mermaid
flowchart TD
    R[Private repository and CI] --> C[Shared contracts and policies]
    C --> B[Backend foundations]
    C --> L[Learning engine]
    C --> I[iOS foundations]
    C --> T[Catalog and content]
    C --> A[AI mocks and evaluation harness]
    C --> O[Delivery tooling]
    B --> X[Cycle and content APIs]
    L --> X
    T --> X
    X --> M[Four skill mock loop]
    I --> M
    A --> M
    M --> P[Adaptive planning and free practice]
    M --> S[Sync privacy and accessibility]
    O --> V[Staging and real AI integration]
    A --> V
    V --> E[Reviewed AI evaluation]
    T --> D[Licensed and reviewed pilot content]
    P --> G[Pilot readiness gate]
    S --> G
    E --> G
    D --> G
    G --> U[Multi week retention pilot]
    U --> F[Release readiness and rollout]
```

The work-package tables are authoritative for detailed dependencies. This overview shows the major opportunities for parallel progress and their convergence points.

## Worktree and environment isolation

Each active agent receives its own branch and working directory. Never run multiple agents in a single checkout where one can change the current branch beneath another.

A planned workspace layout is:

```text
/workspace/language-learning/                  coordinator checkout
/workspace/language-learning-worktrees/core/   learning branch
/workspace/language-learning-worktrees/ios/    iOS branch
/workspace/language-learning-worktrees/ai/     AI branch
/workspace/language-learning-worktrees/content/ content branch
```

Use branch names such as `feat/CORE-01-scoring` and `feat/IOS-05-listening`. Git worktrees provide separate working trees attached to one repository; the repository metadata and some operations remain shared. [Git worktree documentation](https://git-scm.com/docs/git-worktree)

Only the coordinator creates and removes shared worktrees or changes repository-wide configuration. Agents may commit within their assigned worktree but must not reset another branch, delete another worktree, modify common hooks, or run broad cleanup across the shared workspace.

Give each agent a unique Compose project name, database, object-store prefix, host ports, temporary directory, and test-output path. On macOS, assign separate DerivedData directories and simulators or serialize simulator use. Separate source directories do not isolate shared ports or databases automatically.

Use per-branch state only for disposable preview environments. Shared Terraform state has locking and a single apply owner. Feature agents never compete to apply staging infrastructure.

## Ownership locks and contract changes

Keep a small assignment board in GitHub issues or `docs/engineering/assignments.md`, maintained by the coordinator. Record package ID, agent, branch, allowed directories, shared-file exceptions, base commit, dependency versions, and state.

A dependency or shared-file change follows this sequence:

1. Agent identifies the required contract or shared-file change.

2. Coordinator checks downstream consumers and assigns one owner.

3. Owner submits a small compatible prerequisite change with updated fixtures.

4. The change merges and consumers rebase onto the new baseline.

5. Dependent feature branches regenerate artifacts through the documented command.

Do not let every agent edit `uv.lock`, `Package.resolved`, Xcode project files, the same OpenAPI artifact, or the Alembic revision chain independently. Feature-local implementation can remain parallel while these changes are serialized.

The backend migration owner ensures a single supported Alembic head, assigns revision dependencies, and tests upgrades from the previous release. Parallel model work does not justify independent production migration histories.

## Agent task contract

Every assignment should contain enough information to execute without reconstructing the entire conversation:

```text
Package ID and outcome:
Source specification sections:
Base commit and contract version:
Dependencies and current readiness:
Owned paths:
Shared files that require coordination:
Required behavior and explicit exclusions:
Relevant fixtures and API operations:
Acceptance criteria and test commands:
Expected PR size or planned sub-PRs:
Handoff format and known blockers:
```

Require a handoff with branch and commit, changed behavior, contract or migration effects, tests actually run, unresolved limitations, and the next integration action. “Implemented” without this evidence is insufficient.

## Merge and integration procedure

Prefer small pull requests that compile independently. Merge shared contracts and migrations first, then backend implementations, then consumers. Feature branches can remain hidden behind flags while a complete path is assembled.

Before merging, the coordinator verifies acceptance criteria, compatibility, migration ordering, and the relevant checks. After merging, run the affected integration scenario against current main. Do not rerun every expensive evaluation for unrelated documentation changes.

Do not keep a permanent development branch that drifts from main. Use short-lived integration branches only when a coordinated change cannot be made backward-compatible; merge the complete set promptly after its gate passes.

If a contract breaks several branches, pause affected integration, repair the shared contract once, and resume from the new baseline. Adding agents to the broken branches usually multiplies conflicting fixes.

## Work that must remain serialized

Repository creation, shared-contract publication, root dependency updates, migration ordering, app composition changes, shared infrastructure applies, production secrets, signed release publication, and policy changes affecting existing learners each have one owner.

Language review, live audio testing on a single device, and delayed-retention observation also impose real bottlenecks. Agent concurrency cannot remove the calendar time required to observe retention or replace editorial judgment.

# 7 Development environment and automation

## Local and agent environments

Use macOS with a pinned Xcode release for native builds, simulator tests, signing, and physical-device audio checks. Backend, admin, validator, and domain tasks can run in Linux containers. A Linux-only agent may write Swift code but cannot claim it builds without a macOS check.

The bootstrap environment should provide:

- Committed Swift Package Manager, Python uv, and admin package-manager lockfiles.

- A toolchain manifest recording supported runtime and Xcode versions.

- Docker Compose for PostgreSQL, local object storage, and queue testing.

- Deterministic AI mocks selected by explicit configuration.

- Separate configurations for local, CI, staging, and production.

- A non-secret `.env.example` and an environment-validation command.

- A fixture seed command with safe reset scoped to the local test environment.

- Developer instructions for microphone permission, IME input, simulators, and audio routing.

Standardize future task commands such as `make bootstrap`, `make dev-up`, `make migrate`, `make seed-structural`, `make test-domain`, `make test-api`, `make generate-contracts`, `make check-contracts`, and `make check`. The iOS setup should expose documented `xcodebuild` schemes and simulator destinations rather than an agent-specific absolute path.

Each command must state its environment assumptions and side effects. Local reset commands require an explicit local environment and cannot accept production connection strings accidentally.

## Continuous integration layout

| Workflow | Triggers and responsibilities | Required evidence |
| --- | --- | --- |
| Repository checks | Every PR; format, secret scanning, dependency policy, docs and ownership checks | No leaked credentials or malformed repository configuration |
| Backend and domain | Python or contract changes; type checks, unit tests, PostgreSQL integration, queue behavior | Domain and service suites pass |
| Contracts | Contract, route, or generator changes; OpenAPI regeneration and compatibility tests | No uncommitted generated drift or unintended breaking changes |
| iOS | Swift, generated-client, or project changes; simulator build, unit tests, affected UI journeys | Reproducible macOS build |
| Admin and content | Admin, validator, or schema changes; type checks, UI tests, validation vectors | Publication and authorization controls pass |
| Infrastructure | Terraform changes; formatting, validation, policy checks, reviewable plan | No unexplained destructive operations |
| AI evaluation | Prompt, rubric, tokenizer, model, or AI adapter changes | Relevant held-out evaluation report |
| Release candidate | Tagged candidate; full integration, migration, packaging, and recovery checks | Versioned release evidence |

Use an always-present required `ci-gate` job that evaluates which checks apply and fails if a required job fails or is unexpectedly skipped. Path filtering must not let a contract change bypass iOS checks or leave a required check pending forever.

Ordinary PR tests use mocks. Live evaluation runs in a controlled environment with explicit budgets, retained version manifests, and non-production material. Avoid making all CI dependent on provider availability.

Pin third-party Actions to reviewed commit SHAs, keep the default workflow token read-only, and grant write access only to the specific jobs needing it. Code from an untrusted PR must not execute with production credentials.

## Cloud deployment

Keep staging and production infrastructure separate, including databases, buckets, queues, keys, and identity configuration. Use Terraform state locking and environment-specific state. Apply changes through one designated workflow or operator.

Use GitHub Actions OIDC to obtain short-lived AWS credentials. Restrict trust to the repository and intended deployment context using the actual claim format for the new repository, including immutable IDs where applicable; do not copy a historical subject string blindly. [GitHub OIDC for AWS documentation](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

Build API and worker containers once, record image digests, and promote the same artifacts through environments. Run schema changes as explicit release jobs, not automatically from every API replica.

The proposed cloud services remain ECS Fargate, RDS PostgreSQL, S3, CloudFront, SQS, and managed identity. Start with the minimum staging footprint required for validation and enforce budget alerts. Provisioning incurs cost and is an execution-stage action, not part of preparing this plan.

## iOS distribution

Create bundle IDs and entitlements under the selected Apple developer team, validate Sign in with Apple integration, and keep signing credentials out of Git. Use CI-managed ephemeral keychains for distribution where appropriate.

Test on the minimum supported OS and representative newer versions. Include a physical-device audio checklist. Native microphone, Bluetooth, and interruption behavior cannot be established solely through mocked simulator tests.

Local reminders are sufficient initially: calculate them from acknowledged due-state and enabled-module snapshots, respect quiet hours, update after module selection, sync, or time-zone changes, and allow disabling. Add server push only when a concrete cross-device requirement justifies it.

# 8 Test strategy and evidence required

## Policy tests

CORE-01 must include exact arithmetic and boundary tests for below 50%, exactly 50%, exactly 70%, above 70%, and exact 100%. A displayed rounded 100 must not trigger mastery. Cover all 15 nonempty subsets with equal weighting over the required snapshot only, plus the empty-selection state with no cycle and no score. A disabled module is neither a zero nor a pass.

Required speaking vectors include three successes in three opportunities, three successes with two failures, two successes followed by early end, no assessed response after voluntary termination, uncertain recognition, and duplicate turn submission. These produce different outcomes and must not share a generic “completed” flag.

The example L = 8/9, R = 7/9, S = 3/5, W = 3/4 should produce approximately 75.42% while retaining the underlying exact components. Tests should assert policy outcomes as well as displayed values. With only listening and reading selected, scores of 100% and 80% yield 90%, explicitly labeled for those two skills; speaking and writing remain unassessed.

CORE-02 needs deterministic time, same-day episode handling, late events, time-zone boundaries, policy version replay, and a rule that passive exposure cannot advance the assessed scheduler. Use a pinned FSRS implementation; test the adapter and policy mapping rather than reimplementing an unreviewed scheduler. Add disable/re-enable cases that preserve original due dates and elapsed-time risk, exclude disabled work from active queues, and avoid invented missed-attempt failures.

## State and persistence tests

Verify transactional behavior for transcript reveal, response submission, result finalization, and review-event creation. Crash or retry at each boundary and confirm that the resulting state is valid. Also test settings changes during active and paused cycles, stale preference revisions, offline toggles, concurrent devices, and reactivation after a long gap. An existing cycle cannot drop a failed required module or recalculate its denominator because preferences changed.

Test duplicate delivery, worker restart, lease expiry, optimistic conflicts, stale app versions, out-of-order sync, and two devices completing the same episode. Assert one logical learning effect through idempotency and unique constraints; do not promise exactly-once network delivery.

An invalidated assessment must produce an auditable correction and deterministic progress recomputation. A learner’s answer cannot disappear simply because a newer rubric was published.

## Content and language tests

Validate exact sense links, frequency dataset versions, HSK editions, content families, target versus support roles, question evidence, token offsets, and replacement inventory. Reject an asset with a missing or withdrawn dependency.

Use synthetic structural fixtures for foundation tests. Real linguistic evaluation requires separately reviewed material. Keep the held-out evaluation set inaccessible to production-generation tuning workflows where practical.

Test the language-pack interface with an additional structural adapter to expose assumptions about spaces, inflection, script direction, and pronunciation forms. This tests extensibility without producing a second language curriculum.

## AI quality tests

The initial quality gates from the specification are at least 85% exact agreement on each writing dimension and less than 5% false acceptance of target-use failures on reviewed evaluation material. Record sample sizes, confidence intervals, reviewer disagreement, and subgroup performance. These are provisional product gates, not claims about a provider’s measured capability.

Track recognition uncertainty separately from linguistic failure. Evaluate the speech pipeline end to end: transcription alone may look correct while latency, interruption handling, or tutor prompts make the learning interaction unusable.

A prompt or model change needs the relevant regression report. A library formatting change does not require rerunning all paid evaluations.

## Accessibility and privacy tests

Test Dynamic Type, VoiceOver, non-drag alternatives to word selection, keyboard composition, color-independent feedback, and reduced-motion behavior. Mark assessment modes accurately when an accommodation changes which skill is being observed.

Verify microphone and AI consent before processing, prompt stop on exit, and deletion of expired raw audio. Test export and deletion across normal, failed, and queued jobs. Logs and exception reports must omit learner text and recordings unless explicitly collected for a disclosed support purpose.

## Operational release targets

Carry forward the provisional targets: 99.9% core API availability, p95 cached exercise opening below 500 ms on the defined device set, ordinary API responses below 300 ms excluding AI and media, first tutor audio within three seconds under defined conditions, and typical writing feedback within ten seconds when not queued.

Measure these in staging and the pilot. Pending states and retries must remain understandable when the targets are missed.

Before release, demonstrate restore to the proposed 15-minute recovery point and four-hour recovery time objectives, or revise the targets explicitly based on actual architecture. Keep the drill evidence in the release record.

# 9 Feature traceability

Use this mapping to ensure the implementation plan covers the original feature inventory.

| Product features | Primary packages | Completion evidence |
| --- | --- | --- |
| F01 onboarding and settings | BACKEND-03, IOS-04, IOS-09 | Independent skill toggles persist; all-four defaults, none-selected pause, consent, and question language behave consistently |
| F02 starting knowledge | PLAN-03, IOS-09 | Diagnostic estimates do not fabricate mastery |
| F03 and F04 catalog and meanings | CATALOG-01, CONTENT-02, IOS-04 | Frequency, HSK edition, senses, and skill history remain distinct |
| F05 planner | CORE-02, PLAN-01, IOS-09 | Enabled-skill due work and time budgets constrain new vocabulary; reactivation preserves history |
| F06 introduction | IOS-04, CORE-04 | Introduction records exposure only |
| F07 listening | IOS-05, CORE-04, CONTENT-02 | Three valid items, question results, and replacement behavior work |
| F08 reading | IOS-06, CORE-04, CONTENT-02 | Reading comprehension and assistance remain correctly classified |
| F09 collection queue | CONTENT-02, IOS-05, IOS-06 | Selection, sense resolution, deduplication, and relearning work |
| F10 guided speaking | AI-03, AI-06, IOS-07 | Independent-success accounting and close behavior pass |
| F11 writing | AI-04, AI-07, IOS-08 | Two-axis grading, pending state, and revision history pass |
| F12 results and review | CORE-01 through CORE-04, IOS-09 | Scores average only the required snapshot; review bands and weak-skill safeguards apply to assessed enabled skills |
| F13 maintenance | PLAN-02, CONTENT-02 | Exposure and assessment are distinct; mastered senses reappear appropriately |
| F14 free conversation | AI-08, IOS-10 | Personalized topics and separate completion policy work |
| F15 progress | CORE-03, PLAN-02, IOS-09 | Dashboard identifies score scope, inactive history, selected-skill progress, and all-four-skill coverage |
| F16 and F17 continuity and downloads | IOS-02, SYNC-01, IOS-11 | Restart, offline use, atomic module preferences, immutable cycle scope, and multi-device reconciliation pass |
| F18 accessibility | IOS-03, QA-01 | Critical flows pass device and assistive-technology checks |
| F19 account and privacy | BACKEND-03, PRIVACY-01, QA-02 | Authorization, export, consent, and deletion pass |
| F20 content operations | CONTENT-01 through CONTENT-03, ADMIN-01 | Only approved immutable bundles publish |
| F21 assessment operations | ADMIN-02, AI-07, SYNC-01 | Disputes and corrected grades update progress safely |
| F22 notifications | IOS-09 | Opt-in local reminders respect enabled skills, due state, and quiet hours |
| F23 language generalization | CATALOG-01, CONTRACT packages, language-pack tests | Shared engine has no mandatory HSK or whitespace assumptions |
| F24 extended learning | Deferred | Handwriting, pronunciation grading, and exam mode have separate milestones |
| F25 commercial features | Deferred | No subscriptions or billing code is required for the pilot |

The source document remains authoritative for product meaning. If a package intentionally changes a feature, update the corresponding specification and acceptance criterion in the same pull request.

# 10 Proposed repository instructions for agents

Add a concise root `AGENTS.md` during REPO-02 and narrower instructions only where a component genuinely needs different commands or ownership. It should establish these rules:

1. Read the assigned issue, relevant specification sections, architecture decisions, and local instructions before editing.

2. Work only in the assigned worktree and branch. Do not change another agent’s working directory or branch.

3. Respect the package ownership map. Propose shared-contract and migration changes through their designated owners.

4. Use the pinned toolchains and documented task commands. Do not replace the build system to solve a local inconvenience.

5. Keep deterministic learning rules in the learning package and authoritative state changes on the backend.

6. Do not generate production vocabulary, passages, questions, or audio unless the task explicitly belongs to an authorized content stage.

7. Never commit credentials, learner recordings, personal submissions, generated build output, or unlicensed datasets.

8. Add meaningful tests for changed learning behavior and recovery paths. Report exactly which checks ran and which environment they used.

9. Keep pull requests small and update the relevant contract, decision record, or runbook when behavior changes.

10. Do not merge, change repository access, apply shared infrastructure, or publish a release outside the assigned execution scope.

11. Hand off a commit, test evidence, known limitations, and the next required integration action.

12. Stop dependent work when a contract conflict is found; continue independent work while the coordinator resolves it.

These instructions should permit multi-agent implementation within assigned scopes. They should not force agents to ask the user about routine reversible edits or already-authorized development work.

Nested instructions can document iOS simulator schemes, backend migration commands, evaluation dataset handling, or infrastructure state ownership. Avoid duplicating global policies in several files where they can drift.

# 11 Critical path schedule and resource plan

## Critical path

The initial engineering critical path is:

**Repository → contracts → backend and content delivery → cycle orchestration → guided speaking and writing workers → integrated iOS loop → real assessment quality → privacy and sync hardening → pilot readiness.**

Catalog licensing, approved content, and human assessment review form parallel critical paths. If any of those lag, additional frontend coding will not make the app ready for learners.

The release path adds **multi-week retention observation → policy calibration → release candidate → staged distribution**. A retention study cannot be compressed into one long agent session.

## Planning ranges

| Work period | Indicative duration | Parallelism |
| --- | --- | --- |
| Repository and contract baseline | Approximately one to two weeks | Limited; one owner with focused reviews |
| Component foundations | Approximately two to three weeks | High across six lanes |
| Complete mock loop | Approximately two to four weeks | High during module work; lower during integration |
| Real providers and adaptive features | Approximately three to five weeks | High across AI, planner, UI, and admin |
| Hardening and pilot readiness | Approximately two to four weeks | Parallel checks with a shared release gate |
| Licensed data and pilot content | Starts early; estimate after source and editorial sizing | Parallel with engineering; reviewer capacity limits throughput |
| Private retention pilot | Approximately four to six weeks after G5 | Observation and bounded fixes in parallel |
| Release preparation | Approximately one to two weeks, partly overlapping the pilot | Signing and support can start earlier |

These durations overlap and must not be added as a simple waterfall estimate. Retain the original planning range of roughly 12–20 weeks to a usable private pilot with experienced iOS and backend engineering, active product ownership, and sustained Mandarin editorial support. Six agents may improve implementation throughput, but review, integration, hardware testing, and language-quality work still determine delivery.

Re-estimate after G1 using repository-specific tooling results and again after G3 using measured integration, provider latency, and content throughput. Treat estimates as forecasts, not commitments.

## External dependencies to resolve early

| Dependency | First affected work | Planned resolution |
| --- | --- | --- |
| Repository creation and app permissions | REPO-01 | Verify ZiyFaw ownership and grant only needed repository access |
| Private-repository protection entitlement and Actions budget | REPO-03 | Record available controls and an honest fallback |
| macOS build access and physical iPhone | IOS-01 and IOS-03 | Assign an available runner and a device-testing owner |
| Apple developer team and signing access | RELEASE-01 | Establish identifiers and credentials before pilot packaging |
| Cloud account, deployment region, and budget | OPS-03 | Select staging configuration and budget before provisioning |
| AI provider credentials and processing terms | AI-05 | Benchmark approved candidates and record data handling |
| Frequency, dictionary, and HSK source rights | DATA-01 | Resolve sources before production ingestion |
| Qualified Mandarin reviewers | EVAL-01 and DATA-02 | Reserve review capacity and adjudication process |
| Privacy and support ownership | PRIVACY-01 and RELEASE-01 | Finalize retention choices and support responsibilities |
| Pilot participants and study design | PILOT-01 | Recruit only after G5 and define delayed-learning measures |

None of these dependencies prevents writing contracts or running local mock-based development. They should remain visible so they do not appear as surprises at release time.

# 12 First implementation assignments and completion checklist

## First pull requests

Start implementation with this order:

1. **REPO-01 and REPO-02:** create the private repository, import the two specifications, add ownership and agent instructions, and establish the initial folder structure.

2. **REPO-03:** establish the minimal CI and task board without adding unavailable review requirements.

3. **CONTRACT-01:** encode policy defaults, selected-module scoring, immutable cycle scope, exact score components, lifecycle states, and invariants.

4. **CONTRACT-02:** define the first-cycle endpoints and immutable content contracts.

5. **CONTRACT-03:** generate transport baselines, structural fixtures, and compatibility checks.

6. **Foundation fan-out:** assign BACKEND-01, CORE-01, IOS-01, CONTENT-01, AI-01, and OPS-01 to separate agents.

7. **Component continuation:** each lane moves to its next ready package; coordinator maintains migration and contract order.

8. **Integration:** assemble all four modules and their selectable combinations incrementally and pass G3 before treating the codebase as functionally complete.

OPS-01 can begin earlier after REPO-02 if tooling setup would otherwise hold up the contract checks. Its owner must coordinate any root lockfile or task-runner changes.

## Example assignment for the learning agent

**Package:** CORE-01.

**Outcome:** implement deterministic module normalization, scoring over the required-module snapshot, terminal-result eligibility, and band classification.

**Owned paths:** `packages/learning/scoring` and its tests. Shared contract changes go through the coordinator.

**Inputs:** merged CONTRACT-03, the scoring section of the product specification, and the structural scoring vectors.

**Required behavior:** exact boundary handling; equal weights across required modules only; an empty selection creates no score; preserved speaking failures; missing required modules remain pending; disabled modules receive no credit or penalty; technical uncertainty produces no fabricated score; preference changes cannot rewrite historical scores or grant all-four mastery.

**Exclusions:** no API handlers, database migrations, vocabulary data, prompt changes, or UI changes.

**Acceptance:** shared vectors pass, properties keep scores in range, pending-state behavior is tested, and documentation explains the public functions.

**Handoff:** PR, commit, executed checks, and any contract mismatch. This task can complete without a running database or AI credentials.

Use the same format for every agent assignment, with its actual allowed paths and dependencies.

## Definition of package completion

A package is Done when its acceptance criteria pass against current dependencies, code and documentation are merged, relevant tests run in a suitable environment, no shared-file conflicts remain, and the coordinator records its integration status.

A feature that only works in an agent’s mock or unmerged branch remains In progress or In review. A passed unit suite does not stand in for an iOS build, a migration test, or a language-quality review.

## Foundation delivery checklist

- Private repository ownership and visibility verified.

- Product and implementation documents versioned in the repository.

- Agent instructions and ownership map in place.

- Toolchain, local setup, Linux CI, and macOS CI reproducible.

- Shared schemas and generated client checks working.

- Scoring, review, mastery, and attempt invariants tested.

- All-four and selected-module cycles, empty-selection pause, mid-cycle changes, and preserved progress demonstrated with structural fixtures.

- Flagging, correction, early end, timeout, restart, and retry paths demonstrated.

- Backend and iOS state agree after acknowledgement.

- No production lesson bank generated as part of foundation work.

## Pilot readiness checklist

- Selected curriculum sources and rights documented.

- Reviewed pilot content covers intended senses and replacement requirements.

- Guided speech and writing grading pass the held-out evaluation gates.

- Planner and maintenance behavior are understandable and measurable.

- Offline work, multi-device conflicts, and assessment corrections reconcile correctly.

- Consent, export, deletion, retention, and support access controls verified.

- Accessibility and physical-device audio checks pass.

- Staging restoration, queue recovery, budgets, and alerts work.

- TestFlight build, support guidance, and pilot measurement plan are ready.

- All open defects have an explicit release disposition; no unresolved critical defect remains.

## Public release checklist

- Pilot demonstrates acceptable delayed learning and manageable workload.

- Policy and provider versions are frozen for the release candidate.

- Supported app versions and migration compatibility are verified.

- Production configuration and data separation are checked.

- Release artifacts are signed, versioned, and reproducible.

- Incident owner, rollback or forward-fix procedure, and content withdrawal procedure are assigned.

- Post-release checks cover both operational reliability and inflated or erroneous learning results.

The immediate executable starting point is REPO-01 through CONTRACT-03. After that gate, the six foundation lanes can proceed independently under the coordination rules in Section 6.

