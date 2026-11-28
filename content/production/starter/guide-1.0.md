Guide version 1.0. Use this procedure when a user assigns vocabulary entries and explicitly invokes the starter-content workflow. An Astra lead coordinates lighter authoring models, deterministic tools and selective independent review to produce a small, traceable practice bank that can be improved later.

The planning target is **100 usable starter packs in about 90 minutes of elapsed production time**. This is a target to measure, not demonstrated throughput. A starter pack covers one supported teaching objective and contains five written asset records. Complete sense inventories, larger practice banks and full editorial review remain later milestones.

The assigned range, repository, release commit, branch, run identity and ownership token are supplied separately for each conversation. This guide contains no fixed assignment. Saving or reading it does not start workers or schedule background production.

# Execution inputs and prerequisites

Before dispatching workers, resolve the following from the current conversation and authorized repository context. Ask only for indispensable information that cannot be retrieved. Do not ask again for actions already authorized.

| Runtime input | Required interpretation |
|---|---|
| Assigned vocabulary range or list | Stable entry IDs. Resolve an inclusive range to an explicit list; never interpret it as source ranks, teaching order or line numbers. |
| Repository and integration destination | Verify repository identity, visibility, credentials, applicable instructions and the authorized draft integration branch. |
| Immutable release | Exact commit, release ID, source manifest, schemas, validators, components and delivery rules. Use its tools from an isolated checkout. |
| Starter profile | A centrally released profile implementing the reduced deliverables and honest review statuses defined here. Record its actual version and hashes. |
| Ownership and reservations | The release's cross-conversation claim mechanism and reserved IDs for the exact assigned entries. Keep the secret outside committed files. |
| Concurrency allocation | The allowed author and reviewer slots for this run, bounded by the actual tool ceiling and other conversations' allocations. |
| Existing work | Current assets, revisions, frozen objectives, reviews, unresolved issues and prior delivery packages. Resume valid work instead of regenerating it. |
| Stop conditions | Any explicit user deadline, stop request or execution limit. The throughput target alone is not an automatic cancellation instruction. |

One central integration owner must prepare and test the starter profile before repeated production begins. It must support one receptive question, a speaking microtask, reduced initial quantities, pending review on unsampled assets, and delivery without a claim of full-bank completion. It must also provide a tested assembler, validation wrapper, review packet helper, reservation mechanism and revision round trip. Preserve the existing stable-ID, source, hash, ownership and lineage contracts.

Do not make smaller exercises appear compliant by weakening an old full-bank validator locally. If the pinned release lacks the starter profile or permits fewer slots, record the precise compatibility dependency. Continue permitted inventory and evidence preparation; do not create an incompatible private schema. A release or concurrency migration follows the repository's central procedure. The 90-minute budget excludes one-time engineering of these shared facilities; normal run verification, claim handling and final delivery are included and timed.

# Starter pack requirements

Use Simplified Chinese, Standard Mandarin and pinyin. Explanations and translations are English; learner instructions and questions are bilingual English and Chinese. Each asset has one primary assessed or taught sense. Supporting vocabulary does not expand entry ownership.

| Asset record | Exact first-pass requirement |
|---|---|
| Introduction | One concise meaning explanation, one natural example, pinyin, English translation and any pronunciation or usage note essential to this objective. Use example facts that do not disclose the practice answer. Exposure does not establish mastery. |
| Listening script | One natural dialogue or monologue of 50–70 Han characters, identifiable speakers and turns where applicable, delivery notes, and one bilingual A/B/C question that depends on the target meaning. Include the key, a short explanation and exact evidence. Canonical dialogue text joins turn text with newlines and excludes speaker labels. At 180 Han characters per minute, estimated speech duration is approximately 17–23 seconds before pauses. Audio is not produced and duration is not measured. |
| Reading | Present the same 50–70-character passage and comprehension question as an independently usable reading exercise. Supply reading instructions and exact answer evidence. This is an intentional adaptation of the listening script. |
| Speaking microtask | One bilingual situation, one clear communicative goal, one proactive cue eliciting the target sense, a hidden example response and one likely error with a correction. Give enough context to attempt the task without another module. It is a rehearsal prompt, not the full guided-speaking completion protocol. |
| Writing microtask | One bilingual prompt requiring a reason, explanation, comparison or justification; a hidden reference response; a short explanation and acceptable variation; and the existing separate content and target-usage 0–2 dimensions. A missing required reason scores content 0; a stated but thin reason may score content 1. Keep references and feedback hidden until submission. |

These are five records, with one shared receptive passage and question. A cohort of 100 complete packs therefore contains 500 asset records and 100 unique receptive passages. Listening and reading must share a family ID and explicit adaptation relationship. Other materially reused situations must also be linked. The application must account for prior exposure; these linked assets cannot be counted as independent fresh assessment families.

Use reviewed directions and a small centrally versioned set of exercise structures. Generate new semantic content suitable for each objective; do not insert a word into a sentence frame that changes its meaning or grammatical behavior. Keep every module self-contained. Record target vocabulary, needed support and grammar prerequisites. Do not infer learner knowledge from rank or foundation membership.

A pack is usable for this production milestone when its supported objective is recorded, all five required records exist, hard mechanical checks pass, required audits or flagged-case checks are complete, and no blocking finding remains. Unsampled records retain pending independent-review status. This milestone does not confer human approval, application compatibility, publication eligibility or mastery evidence.

# Model routing and concurrency

The preferred lead is **gpt-6-astra with high reasoning**. It owns scope, reservations, state transitions, exceptions, quarantine and delivery. Do not claim to change an already-running parent model. Record requested and actual models when exposed; otherwise leave the actual model unknown.

| Task | Requested model and reasoning | Routing rule |
|---|---|---|
| Orchestration and disputed decisions | gpt-6-astra, high | Lead handles decisions and exceptions; it does not rewrite every routine asset. |
| Counting, hashes, offsets, allocation reconciliation and format checks | Deterministic code | Prefer existing tested tools. Do not create a clerical worker for arithmetic or file hashing. |
| Bounded evidence extraction or explicitly specified formatting that code cannot handle | gpt-6-luna, low or medium | Copy and organize supplied facts. Do not assign Mandarin meaning selection, semantic repair or approval to this role. |
| Routine five-entry starter authoring | gpt-6.1-sol, medium | Use frozen straightforward objectives and reviewed exercise structures, including the small speaking and writing tasks. |
| New objective selection, pronunciation ambiguity, constructions or semantic repair | gpt-6.1-sol, high | Use a small bounded exception job. Defer unresolved difficult objectives instead of simplifying their meaning to meet the clock. |
| Independent objective screening and sampled linguistic audit | Fresh gpt-6.1-sol, high | Must differ from all relevant lexical authors, asset authors and semantic repairers. Never silently lower review reasoning to improve throughput. |
| Run-local deterministic assembly or annotation tooling | gpt-6.1-terra, medium | Use only when engineering is actually needed and within owned paths. Replace an author slot while it runs. |
| Identity, revision lineage, publication gates or family-reservation tooling proposal | gpt-6.1-terra, high | Produce an isolated proposal and regression case for the central owner; do not patch shared standards in a production run. |
| Unresolved semantic dispute | gpt-6-astra, high | Adjudicate from evidence; preserve the independent-review requirement for any changed content. |

The target allocation is one lead, up to four author slots and one reviewer slot: six active agents in total. A lexical exception worker occupies an author slot. Tooling replaces a slot; it does not add an unallocated worker. Use fewer slots if the release or tool ceiling requires it and report the changed throughput conditions.

Every worker uses `fork_turns="none"`, an explicit model, an explicit reasoning effort and a complete bounded packet. Use a fresh worker for each new author batch and audit batch. Reuse a worker chiefly for the one repair of its own output. Workers may not spawn workers. Model identifiers are agent-tool routes, not authorization for external paid API calls, purchases or spending changes.

# Workflow and time budget

The following schedule is for a cohort of 100 assigned entries. Smaller cohorts retain the same gates; larger assignments use successive cohorts without expanding their authorized IDs. Normal preparation and final handoff are part of the measured elapsed time.

```mermaid
flowchart TD
    A["Resolve assigned IDs and existing work"] --> B["Verify release and starter profile<br/>Claim ownership and reserve IDs<br/>Minutes 0 to 10"]
    B --> C{"Supported starter objective available?"}
    C -->|Yes| D["Freeze bounded packets<br/>Four author slots<br/>Five entries per job<br/>Minutes 10 to 50"]
    C -->|No| Q["Record exact unresolved objective<br/>Keep the assigned ID in the shortfall"]
    D --> E["Assemble and validate each handoff<br/>Stream checks while authors continue"]
    E -->|Fails| R["One focused repair with new revision"]
    R --> E
    R -->|Still unresolved| Q
    E -->|Passes| F["Independent sampled audit<br/>and checks of flagged cases<br/>Finish by about minute 75"]
    F -->|Blocking finding| Q
    F --> G["Validate delivery and count actual yield<br/>Commit and push when authorized<br/>Minutes 75 to 90"]
    Q --> G
    G --> H["Preserve improvement queue<br/>Reconcile workers and ownership<br/>Explicitly stop or continue assigned work"]
```

| Elapsed window | Owner | Required result |
|---|---|---|
| Minutes 0–10 | Lead, tools and reviewer as needed | Verified assignment and claim, exact IDs, reusable evidence, screened starter objectives and ready author packets. |
| Minutes 10–50 | Up to four author slots | Twenty jobs of five entries, producing 100 packs if every assigned item is eligible and every job succeeds. |
| Minutes 10–60 | Lead and tools | Deterministic assembly and mechanical checks as each batch arrives; preserve all originals. |
| Minutes 20–75 | One reviewer slot and available author slots | Progressive audits, flagged-case decisions and one bounded repair cycle where needed. |
| Minutes 75–90 | Lead and tools | Final quantities, family and exposure records, validated package, durable handoff, authorized push and ownership closure. |

Twenty author jobs across four slots form five waves. Each five-entry job therefore has an eight-minute planning budget within the 40-minute authoring window. This is an estimate to test. A late worker is not evidence of failure or permission to launch a duplicate; inspect its state and preserve safe handoffs.

## Step 1 Verify and claim

Read applicable environment and repository instructions, the selected release controls and the local checkpoint. Verify the exact commit against the authorized repository. Create an isolated checkout; use the release's materialization, checksum and startup commands without overwriting modified canonical files. Inspect newer activity for conflicts without silently changing the base.

Resolve every supplied ID to its current form, source rank, eligibility, existing objectives and asset coverage. Reject nonexistent or unassigned IDs; do not substitute neighbors. Claim through the actual cross-conversation mechanism using a unique run identity and secret token. Preserve an active matching claim or follow the documented recovery procedure. An agent name or elapsed time does not establish ownership.

## Step 2 Establish the starter objective

Classify each assigned entry into one of three routes:

1. **Existing supported objective:** reuse its reviewed frozen records and evidence. Preserve valid assets and generate only missing starter coverage.

2. **Straightforward new candidate:** a high-reasoning lexical author proposes one source-supported contemporary sense and reading. A different high-reasoning reviewer screens a compact batch before the objective is frozen for starter authoring. This limited screen does not finalize the whole entry inventory.

3. **Unresolved or difficult candidate:** record the exact ambiguity, contradictory evidence, polyphone, construction or missing dependency. Route a bounded exception if time and slots allow; otherwise retain it for later lexical work and count the item as unfinished.

Do not choose a meaning from dictionary candidate order or split slash-delimited glosses automatically. Preserve known additional senses and constructions as outstanding requirements. Use pinned sources; a new source requires the central provenance and rights process. Keep unresolved HSK status explicit and distinguish editions. Do not promote unreviewed traditional forms to interchangeable variants.

For each ready objective, freeze its entry, sense, pronunciation and applicable pattern IDs; meaning; essential usage constraints; source excerpts; support and grammar limits; and objective-screening evidence. Allocate only centrally reserved unused IDs. A reservation shortage becomes an exact dependency, never a locally calculated global next ID.

## Step 3 Prepare and dispatch bounded batches

Group up to five ready entries into an author job. Keep difficult exceptions separate. Give each job the relevant frozen objectives, exact evidence excerpts, reviewed direction components, the five-asset requirements and allocated IDs. Authors supply semantic content; the coordinator's assembler supplies repetitive contract data.

Dispatch fresh workers into available slots with the actual available `spawn_agent` interface. Set `task_name` to the unique job name, put the complete bounded packet in `message`, and set `fork_turns="none"`, `model="gpt-6.1-sol"` and `reasoning_effort="medium"` for a routine batch. Use the high-reasoning route for semantic exceptions. Do not pass full conversation history, entire dictionaries or unrelated entries. Target approximately 3,000–6,000 input tokens for an ordinary job; keep an exception or review packet only as large as its evidence requires.

Keep no more than two selected audit packets waiting for the reviewer. Reassign an author slot to permitted repair or tooling work when review is the bottleneck. Unselected drafts can remain in staging with review pending; they do not become reviewed by waiting in a queue.

## Step 4 Assemble and validate every asset

Verify output against the frozen job before assembly. Code generates common metadata, stable references, exact UTF-16 half-open offsets, source checksums, duration estimates, revision hashes and quantity totals. Use the released starter schema and helpers unchanged.

Check every asset for required fields, exact IDs and allocations, supported objective references, bilingual field presence, aligned A/B/C options, one receptive question with a declared key, exact answer-evidence spans, hidden reference visibility, writing rubric structure and revision lineage. Mechanical checks establish structural validity. They cannot establish that a key is defensible, that bilingual text is equivalent or that a question truly depends on the target; those remain author responsibilities and the subjects of actual audits.

Use deterministic annotation as provisional analysis. Verify the target reading against the frozen objective; flag uncertain segmentation or supporting readings. Do not expose automatically selected support glosses as reviewed meaning. Preserve all required annotations, exceptions and confidence or review fields permitted by the released profile. Check known risky constructions and near-duplicate output automatically, then send genuine semantic uncertainty to the high-reasoning reviewer.

Use the release's disposable overlay where tools require aggregate files or write global reports. Do not change shared validators, canonical aggregates, global registries, coverage reports, application code or contracts. Preserve original repository-relative evidence paths through the approved packaging helper; never rewrite historical record bytes to make path conventions agree.

## Step 5 Audit selectively and repair once

Let N be the number of assigned entries requiring new or revised starter content in the cohort. Audit at least `ceil(0.10 × N)` complete packs, or every available pack if fewer than that pass mechanical checks. Choose the base sample reproducibly from those entry IDs using a recorded seed, independently of output quality. Retain unavailable selected items as unavailable, and fill their audit places deterministically from remaining valid packs. Do not choose only the cleanest outputs. Cover each active author slot and each used template where feasible; add audit cases if required for that coverage. Existing unchanged, already-reviewed content keeps its original evidence after hash and dependency checks; do not manufacture a new review date.

The random sample and all flagged cases are separate obligations. Every flagged semantic or pronunciation issue must receive an actual decision before the affected asset can count as usable. A large flagged queue reduces yield or extends elapsed time; it is not permission to waive review. Use fresh high-reasoning reviewers for bounded audit packets, normally one or two starter packs at a time.

For sampled listening and reading, first provide passage, instructions, questions and options without keys, explanations or answer evidence. Save the reviewer's answers and input hashes before revealing those fields through the released helper. Then check target use, Mandarin naturalness, bilingual equivalence, key validity, evidence and distractors. Review speaking cues, hidden examples, corrections, writing prompts and rubrics, and introductions in the same sampled packs. This is a bounded starter audit, not the full later annotation and pedagogical review.

Bind every decision to exact asset ID, revision, content hash, reviewer identity, reviewer assignment, input hashes and audit scope. Record any blinding breach. Unsampled assets remain independently unreviewed; a passing sample never approves them individually. Store the limited audit in the released starter audit records. If an existing review-status field asserts comprehensive review, leave it pending until that review actually occurs.

Classify wrong target meaning or reading, unusable Mandarin, incorrect or ambiguous keys, answer leakage, invalid identity or provenance, and invalid lineage as blocking for the affected deliverable. Record minor improvements without treating them as full editorial approval. If a problem suggests a shared prompt, template, source or assembler defect, quarantine the affected dependent batch and investigate it; do not assume one corrected sample resolves the rest.

Allow one focused repair attempt in this first pass, followed by affected mechanical checks and an actual independent recheck. Preserve the original and increment the revision. A materially changed receptive assessment gets a fresh blind reviewer. If the repair still fails, retain the asset and precise issue in the later queue; do not accept an intermediate failed revision. Shared-tool defects become central proposals with reproductions.

## Step 6 Deliver and reconcile

Build one package using the release's delivery schema and directory layout. Include exact current revisions, source and author provenance, all predecessor histories, actual audit records, pending-review flags, family links, required dependencies, quantity totals and the improvement queue. Validate the package with the pinned tools. A failed gate blocks the affected delivery; preserve the evidence and deliver the valid portion where the schema allows it.

Report known adaptations and exposure exclusions. Initial-primary and full-reserve readiness remain separate. This reduced pack normally fails the full-bank gates; do not weaken them or describe five starter records as thirteen initial assets. Recompute relationships after quarantine so that withdrawing an intermediate asset does not erase a known transitive exposure exclusion.

Commit and push the owned branch and create or update a draft PR when authorized by the runtime assignment. Bind the exact delivery-manifest hash through the documented ownership transition. Reconcile every worker and local lease, then release or suspend ownership according to the actual stopped or continuing state. Leave canonical import to the integration owner. No merge, publication, audio, visibility change, application change or spending change is included.

# Tasks included and excluded

| Area | Included in this pass | Excluded or deferred |
|---|---|---|
| Scope and authority | Exact assigned IDs, immutable release, active ownership, existing-work reconciliation and reserved allocation | Expanding the range, substituting easier neighbors or editing supporting vocabulary entries |
| Lexical work | Reuse of supported objectives; limited independently screened new objectives; explicit ambiguity records | Exhaustive sense research and finalization of the whole entry; silent deletion of known senses |
| Asset quantity | One introduction, one listening script, one reading adaptation, one speaking cue and one writing task for the selected objective | Three assets per practice modality, all selected senses and any other full-bank extras |
| Receptive design | One shared passage and one bilingual A/B/C question with exact evidence | Separate original listening and reading stories; three questions per exercise |
| Speaking | One independent rehearsal cue with hidden model and a likely correction | Full guided briefs, three fresh elicitation opportunities and the guided three-success completion workflow |
| Writing | One reason-bearing microtask, hidden reference and separate content and target-usage scores | A bank of three scenarios, extensive rubric calibration and exhaustive variation lists |
| Review | Mechanical checks on every record; independent sample audit and decisions on flagged cases | Full independent linguistic and contextual-annotation review of every asset; blind solving of every unsampled receptive item |
| Annotation | Exact structural bindings, target verification and provisional support analysis | Treating automated support glosses or longest-match segmentation as established contextual meaning |
| Diversity and families | Immediate linking of known adaptations, duplicate detection and honest readiness reports | Comprehensive manual comparison of every pair and receptive replacement-family reserves |
| Repair | One bounded attempt and actual affected recheck | Repeated polishing, repeated failed repair cycles and accepting failed intermediate revisions |
| Delivery | Versioned package, actual quantities, exact provenance, durable handoff and authorized draft PR | Canonical integration, human approval, learner publication or claims of application readiness |
| Engineering | Released tools and permitted run-local assembly | Per-conversation schema forks, shared-validator changes, application adapters, migrations and root configuration changes |

The full later target remains three listening, three reading, three speaking, three writing and one introduction per taught sense, plus recorded extras. A starter exercise may need a reviewed revision or redesign before it satisfies those later requirements. Preserve useful existing surplus assets.

# Assignment packets and durable state

Create one frozen objective packet and family plan for the cohort, then give each worker only its relevant subset. The actual job envelope must contain every field required by the release. Fill values before dispatch; placeholders in a worker's real packet are not allowed.

At minimum, bind `job_id`, `batch_id`, `role`, requested model, reasoning effort, worker identity, dataset/source/schema/profile versions, prompt and validator versions, input hashes, entry/sense/pronunciation/pattern IDs, allocated asset IDs, required outputs, lexical packet, evidence excerpts, allowed support, grammar prerequisites, scaffold rules, development examples, owned paths, validation commands, explicit exclusions, handoff path, unresolved-issue format and exact task. Empty lists are valid only when genuinely inapplicable.

Use the release's exact owned directory shape. Workers write only their declared job outputs. They may not allocate global IDs, alter another worker's files, read answer-bearing sources during blind review, change job state or declare their own work independently approved. Only the lead or its deterministic coordinator changes state.

Maintain a durable local ledger with run and claim references, job and lease state, actual contributors, attempts, repair count, input/output hashes, quantities, review references, blockers, next actions and observable stage timestamps. Use the released state vocabulary, including lexical preparation, frozen, authoring, mechanical validation, independent review, repair, accepted draft where actually justified, blocked and quarantined. Record starter completion separately if the released profile supports it; never repurpose full-review acceptance for unsampled content.

After interruption or compaction, reload the ledger and current manifest, verify ownership and exact hashes, and resume the next valid state. Do not rerun original builders over repaired outputs. Preserve safe in-flight handoffs and historical packages byte-for-byte.

# Asset identification and later improvement

Identification and provenance are mandatory from the first pass. They are inexpensive to automate and make later editing possible without regenerating the bank.

| Record | Required purpose |
|---|---|
| Entry and sense IDs | Identify the stable vocabulary entry and the exact teaching objective. Keep additional senses and unfinished inventories visible. |
| Asset ID and type | Give each exercise a permanent identity from the central reservation. Wording changes do not create a new identity by themselves. |
| Revision and contract content hash | Identify the exact version generated, checked, reviewed or presented. Use the shared hash function. |
| Predecessor and repair assignment | Bind the immediate earlier revision and actual repairer. Retain the full chain and original files. |
| Family ID and dependency links | Track adaptations, shared passages, materially related situations and downstream revisions affected by a change. |
| Source and author provenance | Preserve lexical evidence, source versions, actual authors, requested and exposed actual models, prompt versions and frozen input hashes. |
| Separate review statuses | Distinguish generation, mechanical checks, audit scope, full model review, human approval, integration and publication. |
| Improvement issue | Bind asset ID, revision, hash, affected field, severity, finding, evidence, proposed next action and responsible role. |

Maintain a queue with distinct reasons: missing starter assets, unresolved lexical objectives, failed checks, semantic or annotation concerns, sample findings, missing full-bank coverage, and later editorial improvements. Prioritize blocking errors and credible feedback, then high-use content and unresolved meanings, then expanded coverage and polish. Feedback must identify the asset and revision; do not rely on the Chinese word alone.

For a later improvement:

1. Load the exact revision, frozen objective, source evidence, prior findings and family dependencies.

2. Assign a bounded repair using the same complexity-based model routing. The author does not review its own change.

3. Preserve the predecessor, increment the revision, regenerate affected offsets and annotations, and compute new hashes.

4. Run affected mechanical checks and obtain the required independent review bound to the new revision. Use a fresh blind solve when the assessment premise changes.

5. Recompute family and exposure relationships, update the issue and delivery records, and retain rejected or superseded versions.

6. Use new reserved IDs for additional exercises. If lexical research changes the objective, record an explicit sense reconciliation; never silently repoint an existing asset to a different meaning.

Any learner attempt must remain associated with the asset revision actually presented. Editing content does not rewrite past attempts, past reviews or past evidence. Human approval and publication follow their own authorized gates after the content is ready.

# Measurement and final handoff

Record elapsed time for normal setup, objective work, authoring, assembly, waiting, audit, repair and packaging when observable. Separate elapsed time from summed agent time; overlapping jobs cannot be added to estimate wall-clock duration. Record one-time engineering separately and also report total run elapsed time. Leave unavailable token usage and monetary cost null. Do not claim a measured model advantage from requested model labels.

For each cohort report assigned entries, usable starter packs, partial packs, deferred entries, authored records, mechanical passes, sampled and flagged records actually reviewed, full independent approvals, quarantined revisions and human approvals. Count a pack only when all five required records meet the starter definition. Existing completed packs are retained and reported separately from newly produced packs; do not inflate generation throughput by counting them again. Reused listening/reading presentations are two asset records and one unique passage.

Compute usable-pack yield against all assigned entries. If 87 of 100 packs qualify, report 87 of 100, together with the remaining IDs and reasons. Do not report 100 merely because every entry was inspected. For partially covered polysemous entries, report objective-level starter completion and whole-entry incompleteness separately.

The 90-minute target is a planning and measurement target. Report overruns honestly. Do not erase gates, silently omit assigned IDs or call an ordinary delay an indispensable dependency. Follow an actual user deadline or stop instruction. For a longer authorized assignment, continue through its remaining cohorts without asking whether to proceed; carry precise deferred-work records forward. Any bounded first-pass deferral must use the declared policy and remain visible as unfinished content.

The final handoff must give the runtime scope and forms, release/profile versions, branch, content commit, draft PR, delivery path and exact manifest hash, ownership state, actual quantities, review coverage, initial-primary versus full-reserve readiness, blockers, improvement queue and exact restart commands from the pinned tool interfaces. Reconcile all workers and leases before stopping. State explicitly whether execution has stopped and never imply unattended background work after the conversation ends.

# Instruction for a future Astra conversation

Use this guide with the assignment and immutable release supplied in the current conversation. Verify that the release implements the starter profile, preserve existing work and ownership, and execute the bounded workflow using the specified model routes. Optimize repeated preparation and assembly, retain the declared quality floor, and measure actual usable-pack throughput. Keep this reusable guide free of per-run ranges, secrets, branch names, commits and progress records; store those in the run's authorized ledger and delivery package.

