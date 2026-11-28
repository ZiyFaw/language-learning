**Product and engineering specification · Version 1.1 · 4 November 2026**

This iOS app teaches Mandarin through a shared vocabulary curriculum and four connected skills: listening, reading, speaking, and writing. Vocabulary enters the curriculum primarily by usage frequency, carries versioned HSK classifications, and is practiced across its distinct meanings and natural usage patterns. A fifth module provides open AI conversation informed by the learner’s recent practice. All four skill modules are enabled by default; learners can independently activate or deactivate them in personal settings.

The central design decision is to make **a vocabulary item, a specific meaning, and a language skill** the smallest tracked learning unit. A single word-level percentage remains useful as a summary, but it cannot represent all the evidence needed to choose the next exercise.

This specification covers product behavior, scoring, review scheduling, content infrastructure, data structures, iOS and backend architecture, quality controls, and delivery. It defines the foundation only. Creating vocabulary lists, example sentences, passages, audio clips, questions, or a production content bank is a later workstream.

# 1 Product goals and scope

## Learning goals

The learner should be able to recognize a word in speech and text, use it naturally in conversation, and express a meaningful thought with it in writing. Learning must transfer across situations rather than depend on remembering a particular flashcard or passage.

The curriculum should introduce useful vocabulary steadily while reserving time for weak skills, previously studied meanings, and recently mastered vocabulary. Earlier vocabulary should become the supporting language of later exercises.

## Initial audience and assumptions

The initial product serves adult, independent Mandarin learners, beginning with English as the interface and explanation language. It supports beginners and returning learners; an initial diagnostic estimates starting knowledge without declaring entire frequency bands mastered.

The first implementation uses simplified Chinese, standard Mandarin audio, and pinyin. Traditional forms belong in the data model from the beginning, but a complete traditional-script experience requires reviewed mappings and regional vocabulary choices. Writing initially means composition using the Chinese keyboard or system handwriting input. Handwriting recognition, stroke order, and character drawing assessment are separate future features.

Daily practice should accommodate a user-selected time budget. A complete new-word cycle with all four modules enabled may take roughly 15–25 minutes, an estimate to validate in usability testing. The app must support splitting it across sittings and should not promise several complete new-word cycles in a five-minute session.

## Product boundaries

The initial release includes the full four-skill learning loop with personal module selection, shared progress, contextual review, flagging and vocabulary collection, free conversation, account sync, and content administration.

Later work may add handwriting instruction, explicit pronunciation scoring, exam preparation, more languages, teacher tools, social features, and subscriptions. HSK coverage is useful curriculum metadata; it is not a claim that the app certifies HSK proficiency.

# 2 Core design decisions

| Topic | Default design | Reason |
| --- | --- | --- |
| Learning unit | Vocabulary item × sense × skill | Separates recognition, production, and different meanings |
| Introduction order | Frequency first, subject to prerequisites and suitable content | Preserves usefulness without assuming every frequent word is already known |
| Proficiency classification | Versioned HSK mappings, independent of frequency | Exam lists and real usage measure different things |
| Module activation | Independent listening, reading, speaking, and writing toggles; all on by default | Personalizes structured practice without changing skill history |
| First practice cycle | Introduction, then enabled modules in listening → reading → speaking → writing order | Skips disabled modules while preserving the learning sequence |
| Comprehension volume | Three items and three questions each in every enabled receptive module | A configurable starting policy |
| Speaking completion | Three independently correct uses across distinct opportunities | Repetition of a correction does not establish independent use |
| Writing assessment | Content and vocabulary usage, each scored 0, 1, or 2 | Implements the requested three-level scale |
| Overall score | Equal weight across the modules required by the cycle snapshot; display that scope | Disabled modules contribute neither zero nor credit |
| Score from 50% through 70% | Medium-term revision | Explicitly fills the unspecified range |
| A perfect cycle | Mastered in the assessed skills for the sense, subject to validity and coverage | All-four-skill mastery requires valid evidence in all four skills |
| Maintenance after mastery | Reuse within later content; no standalone mastery reviews by default | Preserves the requested final rule |
| Optional stronger retention policy | Delayed confirmation and occasional dedicated checks | Available as a clearly separate product policy |
| AI responsibilities | Generate or assess language; return structured evidence | Application code owns scoring, progress, and session termination |
| Content strategy | Reviewed, versioned assets selected at runtime | Makes quality and difficulty inspectable |
| Delivery architecture | Native iOS app and a modular backend | Fits the platform and avoids unnecessary distributed systems |

Two tensions need explicit treatment. First, “occasionally repeat recently mastered words” and “only reintroduce them through future examples” are reconciled through deliberate selection of future content containing recently mastered words. Dedicated review of mastered vocabulary remains an optional policy. Second, a perfect result immediately after teaching is a product milestone, not proof of permanent retention. The interface should say what was demonstrated and when.

# 3 Feature inventory

“Core” means required for a usable first release, including its supporting operations. The roadmap later separates the small pilot from the broader catalog.

| ID | Feature | Required behavior | Scope |
| --- | --- | --- | --- |
| F01 | Onboarding and preferences | Independently enable listening, reading, speaking, and writing; choose goals, study time, question language, script, audio preferences, and reminders | Core |
| F02 | Starting knowledge | Self-assessment and a short diagnostic; allow starting from the beginning | Core |
| F03 | Vocabulary catalog | Search by characters, pinyin, translation, HSK edition, frequency band, and learning status | Core |
| F04 | Meaning and usage detail | Show distinct senses, pronunciation variants, usage patterns, and progress by skill | Core |
| F05 | Study planner | Balance enabled-skill reviews, compatible unfinished cycles, new vocabulary, and contextual maintenance | Core |
| F06 | Word introduction | Form, pronunciation, selected meaning, and one example before practice | Core |
| F07 | Listening | Short scenario audio, comprehension checks, replay, and flagging | Core |
| F08 | Reading | Dialogue, paragraph, or short story with comprehension checks | Core |
| F09 | Vocabulary collection | Reveal assistance, select unknown spans, resolve vocabulary, deduplicate, and queue | Core |
| F10 | Guided speaking | Proactive AI conversation, corrections, attempt tracking, and automatic close | Core |
| F11 | Writing | Reasoned response, two-axis rubric, feedback, and optional revision | Core |
| F12 | Results and review | Assessed skill scores, a clearly scoped aggregate, preserved inactive-skill history, next action, and review dates | Core |
| F13 | Mastery maintenance | Reuse learned vocabulary in subsequent material and track actual exposure | Core |
| F14 | Free conversation | AI-led topics based on recent work and interests; optional feedback | Core |
| F15 | Progress dashboard | Skill gaps, sense coverage, due workload, frequency coverage, and HSK coverage | Core |
| F16 | Continuity | Save drafts and session position; synchronize safely across devices | Core |
| F17 | Downloads | Download selected listening and reading material and queue offline attempts | Core |
| F18 | Accessibility | Dynamic Type, VoiceOver, usable text selection, and accessible alternatives | Core |
| F19 | Account and privacy | Sign-in, export, deletion, microphone permissions, and AI processing consent | Core |
| F20 | Content operations | Import metadata, validate, review, publish, withdraw, and replace assets | Core |
| F21 | Assessment operations | Inspect disputes, track model quality, and correct erroneous assessments | Core |
| F22 | Notifications | Optional reminders with quiet hours and time-zone handling | Core |
| F23 | Language packs | Add another language through data and adapters rather than new learning flows | Foundation now; second language later |
| F24 | Extended learning | Handwriting, pronunciation assessment, and exam-specific modes | Later |
| F25 | Commercial features | Plans, purchases, entitlements, and usage limits if monetization is selected | Later |

# 4 Vocabulary and curriculum model

## Vocabulary items and senses

A vocabulary item is a teachable lexical entry, which may be a word, a fixed expression, or a multiword phrase. Characters are a related layer, not interchangeable with words. Store stable identifiers independently from displayed spelling.

Each entry contains language, canonical form, alternate forms, pronunciation records, part of speech, sense records, frequency records, classification mappings, and provenance. The same written form may require distinct entries or senses when pronunciation or grammatical behavior changes. The learner can study one sense before encountering others.

A sense describes a meaning with its own usage constraints. A usage pattern describes how that meaning behaves: grammatical construction, common collocations, register, speaker relationship, domain, and relevant contrasts. Situations are separate: the same sense can appear in shopping, work, family, or travel without becoming a new dictionary meaning.

The content model must distinguish these dimensions. Otherwise, twelve superficial scenario changes may leave important meanings unpracticed.

## Frequency ordering

Use a selected, versioned frequency dataset with a stable ranking. Store source, corpus domain, observation period, normalization rules, tokenizer version, license, raw frequency when available, rank, and dataset version.

Maintain spoken and written frequency measures when available. The first curriculum can use one reviewed composite ranking; its blending method and tie-breakers must be documented. Frequency is corpus-dependent. A subtitle ranking, a news ranking, and a general web ranking are not interchangeable.

A possible evaluation baseline is wordfreq, which combines multiple sources and supports Chinese. Its repository describes the frequency data as a snapshot through about 2021 and does not expect continued data updates. Its code and data carry different licensing and attribution requirements. Evaluate it as a candidate input, preserve its normalization and credits, and do not treat it as a current authoritative list or export an attribution-free word list. [wordfreq documentation](https://github.com/rspeer/wordfreq)

Offer curriculum targets such as the top 3,000, 5,000, or 10,000 entries from the selected dataset. Do not create three independent curricula or imply that those counts guarantee fluency. The launch catalog can be much smaller while using the same model.

New vocabulary selection follows this order:

1. Exclude entries covered by an eligible unfinished cycle, mastered in all currently enabled skills for the relevant sense, or intentionally suspended. A newly enabled skill may still require work on an entry already mastered in other skills.

2. Require approved content for the enabled modules and manageable grammar prerequisites. Missing content for a disabled module must not block an otherwise eligible plan.

3. Prefer the next eligible item in frequency order.

4. Admit a limited share of learner-requested vocabulary from the collection queue.

5. Record why an item was introduced or deferred so the curriculum remains explainable.

A low numeric rank means more frequent. A learner who manually adds an advanced word does not thereby advance their general frequency level. Track coverage across bands and actual known entries rather than using the highest rank ever seen.

## HSK and other classifications

Represent proficiency classifications as mappings to a named framework and edition. Each mapping includes the entry or sense, level or level band, source reference, and mapping confidence. Permit “not listed” rather than inventing a level.

The official HSK site describes both the transition from the earlier six-level system and the newer three-stage, nine-level framework, with vocabulary included in the syllabus. Preserve edition-specific mappings and grouped levels when that is how the source represents them. Do not silently substitute a general proficiency standard for an exam syllabus. [Official HSK overview and syllabus links](https://www.chinesetest.cn/HSK?lang=en)

HSK filters and coverage reports are separate from the default introduction sequence. An optional exam-focused mode may later constrain selection by a chosen HSK edition.

## Beginner support and grammar

“More common than the target” does not mean “known to this learner.” The first few frequency entries also cannot form realistic passages using only earlier entries.

Use an explicitly taught foundation set of essential function words, basic grammar, and pronunciation guidance. Track these as learning evidence, not as automatically mastered vocabulary. Content can include a small, declared set of glossed support terms when a strict frequency ceiling would make it unnatural.

Introduce the common sense first. Schedule other common meanings and constructions as separate objectives; defer rare or specialized meanings until useful. Show coverage as “common senses covered” and disclose remaining senses. Never claim exhaustive mastery of every possible context.

# 5 Learning cycle and study planning

The main navigation has five destinations: **Today**, **Vocabulary**, **Practice**, **Progress**, and **Settings**. Today presents the next useful action, estimated time, unfinished work, and the amount of review already due. Practice includes free conversation and optional skill-focused work.

A study session is one sitting. A learning cycle is the set of activities for one vocabulary sense and a fixed snapshot of its required modules, and can span multiple sessions. A review episode may test only the skill currently due.

## Personal module settings

Settings → Practice modules provides independent switches for listening, reading, speaking, and writing. All four are enabled for a new learner. Save the chosen set per learner and learning language and synchronize it across devices. These are learning preferences, not deployment feature flags.

New structured cycles and review plans use only enabled modules, in the usual listening → reading → speaking → writing order. Keep the introductory card and optional pronunciation playback. Module toggles do not disable free conversation, dictionary audio, or the learner’s access to historical results. If every module is disabled, show that structured practice is paused, create no new structured cycle, show no score for the paused plan, and leave free conversation available. Historical results and an explicitly resumed original cycle retain their own scopes.

Each cycle stores its required-module set and preference revision when created. A setting change affects subsequent cycles and plans, not the denominator, requirements, or committed results of an existing cycle. When resuming a cycle whose snapshot differs from current settings, offer continuation with the original requirements or stopping it as incomplete and starting a new plan. Preserve completed attempts in either case; never remove a failed module retroactively.

Disabled skills keep their history and due state, but contribute no workload or notifications to new plans. Re-enabling a skill restores its existing learning state and fits overdue or unassessed work into the study budget. Do not award mastery, reset memory history, or count the disabled period as failed attempts.

## Practice sequence

```mermaid
flowchart TD
    A[Today plan] --> S{Any modules enabled}
    S -->|No| P[Structured practice paused]
    S -->|Yes| B{Existing enabled work due}
    B -->|Yes| C[Review enabled skills or resume agreed cycle]
    B -->|Capacity for new work| D[Introduce next eligible sense]
    D --> E[Practice enabled modules in order]
    E --> I[Score the cycle module scope]
    I --> J{Result policy}
    J --> K[Short medium or long revision]
    J --> L[Mastery in assessed skills]
    L --> M[Reuse in later content]
    M --> N{Assessed lapse or unknown flag}
    N -->|Yes| C
```

The introductory card shows the written form, pronunciation playback, pinyin preference, selected meaning, part of speech when helpful, and one contextual example. It can mention that additional meanings exist without teaching them all at once. Viewing the card is exposure, not a successful retrieval.

With all four modules enabled, the default first cycle contains three listening clips, three reading passages, one guided speaking conversation, and one writing task. With a subset selected, retain those requirements only for the enabled modules. The learner can pause between activities. Deferring a module that is required by the cycle snapshot keeps it pending; a module absent from that snapshot is not required and receives no score.

Before introducing new work, estimate the time required by enabled-skill reviews and compatible unfinished cycles. A proposed starting allocation is roughly 60% review or continuation, 30% new learning, and 10% maintenance when there is enough work in each category. These are adjustable planning targets, not mandatory quotas. Maintenance is usually embedded inside the other categories.

If reviews already exceed the time budget, recommend a review-focused day and reduce new introductions. If no reviews are due, allocate the available time to new work. Show the learner when they choose to exceed the recommended workload.

# 6 Listening and reading

## Listening sequence

Each listening item is a realistic micro-scenario in a monologue or conversation, normally 15–30 seconds. It must communicate something substantive enough to support comprehension questions without packing in excessive detail.

For each of three items:

1. Present a brief scenario label without revealing the answers.

2. Play the audio with pause and replay controls. The transcript remains hidden.

3. Present three comprehension questions after listening.

4. Save the first submitted answers, show feedback, and continue.

5. Record the asset version, target sense, supports used, and item outcome.

Questions should cover meaning, a meaningful detail, and an implication or relationship where the clip supports one. Do not force an inference question into a clip that lacks enough information. At least one question per item must require understanding the target sense; keyword spotting alone is insufficient.

English and Chinese question versions should assess the same fact. Store reviewed localized versions. The question-language setting applies to the next unstarted item so changing languages cannot reset an attempt. Chinese questions must fit the learner’s reading level; answer grammar should not become an unintended writing test.

Use objectively scored response formats initially, such as multiple choice or structured selection. Short free-text answers can follow once semantic grading is calibrated. Record replay count and playback speed as context; do not impose an unvalidated arbitrary penalty. Answer-revealing assistance prevents that item from establishing unassisted mastery.

## Reading sequence

Each reading item is a dialogue, paragraph, or short story linked to the target sense and selected supporting vocabulary. Three passages with three questions each are the default cycle.

Passage length follows reading level and estimated reading time, not a universal character count. The text remains visible while answering, so this module measures supported reading comprehension rather than memorization. The questions must still require understanding the passage and target usage.

Audio playback or full translation during assessment changes the task. Offer those aids through the assistance flow and mark the item accordingly. Normal navigation, zoom, Dynamic Type, or VoiceOver controls do not themselves constitute failure.

## Flagging and vocabulary collection

The flag action is a learning aid, distinct from reporting broken or inappropriate content.

Before entering assistance, show an explanation with Continue and Cancel. For listening, explain that the transcript will become visible and the current item will be replaced even if no words are selected. For reading, explain that vocabulary lookup and assistance will open and the current item will be replaced; the text was already visible.

Canceling this initial explanation leaves the current item untouched. Confirming it atomically changes the item to assisted before revealing anything. The learner can then:

1. Read the transcript or assisted passage.

2. Tap or highlight unknown words or phrases.

3. Adjust the selected span when Chinese segmentation is ambiguous.

4. Choose the intended dictionary entry or sense from candidate matches.

5. Add selected entries to the collection queue, or leave with no additions.

6. Continue with a replacement item or defer the remaining module.

After assistance has opened, returning without selections still replaces the item. Preserve already submitted results rather than allowing flagging to erase a low score. An unfinished flagged item is excluded from the scored item count and replaced; it is not scored as zero. If the item was already submitted, its replacement is extra practice for that slot and cannot replace the committed score.

The queue records the source item, exact span, context reference, selected sense if known, and time. Deduplicate by vocabulary and sense. If the learner flags an already mastered sense as unknown, create a relearning request. An unresolvable phrase remains a saved lookup item rather than becoming a fabricated dictionary entry.

Selection must support Chinese token boundaries, phrases, punctuation, and alternate segmentation. Store token IDs and well-defined Unicode offsets against an immutable text version; never rely on splitting by spaces.

Avoid an endless replacement loop. After a configurable limit, initially two replacements for a module, offer easier material or defer the module. Do not award a perfect cycle from an incomplete or repeatedly bypassed assessment. Already seen variants remain ineligible as fresh evidence for that cycle.

If no replacement exists, preserve progress and explain that the remaining practice is pending. Do not silently recycle the revealed item as a new test.

# 7 Speaking writing and free conversation

## Guided speaking

The tutor receives the target entry, intended sense and usage pattern, learner knowledge snapshot, frequency ceiling, scenario, support vocabulary, language preferences, and a bounded recent history.

It leads the conversation proactively. Each meaningful prompt creates a target-use opportunity. The tutor asks a pointed question, listens, responds naturally, and redirects when the learner avoids the intended vocabulary. It corrects unnatural usage briefly and then creates a fresh opportunity.

A successful use must be attributable to the learner, semantically appropriate for the intended sense, sufficiently natural for the level, and understandable. Repeating the tutor’s supplied correction verbatim is assisted practice. Repeating the same utterance or saying the target word several times in one turn cannot create multiple successes.

Each opportunity receives one of these outcomes:

| Outcome | Meaning | Progress effect |
| --- | --- | --- |
| Correct independently | Appropriate target use without an answer supplied | Adds one success |
| Incorrect or unnatural | Correction required for the target usage | Counts as a failed opportunity |
| Target not used | A valid elicitation opportunity was answered without the target | Counts as a failed opportunity |
| Assisted | Learner follows supplied wording or a direct answer hint | Counts as a failed independent opportunity |
| Uncertain recognition | Audio or transcription cannot support a judgment | Retry without a failure |
| Invalid prompt | Tutor failed to create a reasonable opportunity | Exclude and replace |

The tutor ends positively once three independent successes have been confirmed across distinct opportunities. Application code, not the conversational model, controls the counter and terminal state. Successes need not be consecutive, but earlier failures remain in the score.

The learner may choose “End practice” at any time. A confirmation distinguishes ending with the current result from pausing. Voluntary early termination records that the three-use goal was not achieved. A crash, microphone denial, call interruption, or provider failure pauses the activity without inventing learner failures.

Use an initial safeguard of eight assessable opportunities or about eight minutes, whichever comes first. Reaching the limit produces an incomplete-goal result and a supportive next step, rather than an endless conversation.

The tutor should preferentially use more frequent vocabulary that the learner is likely to know. Validate generated tutor turns against the approved support set before speech synthesis. Regenerate an overly difficult turn, or explicitly gloss a necessary exception. A prompt alone cannot guarantee vocabulary compliance.

Automatic speech recognition is not a reliable standalone pronunciation examiner. First release speaking scores assess communicative vocabulary use. Tone and pronunciation assessment require a separately validated audio-based capability; transcript correctness alone is insufficient.

## Writing

The writing task asks for a sentence or short paragraph using the intended sense and a reason, explanation, comparison, or justification. Prompt complexity scales with ability: a beginner should be able to provide a short reason without being forced into advanced grammar.

Evaluate two dimensions on three levels:

| Score | Content and reasoning | Vocabulary usage |
| --- | --- | --- |
| 0 | Does not address the task, is not interpretable, or gives no required reason | Target is absent or used with the wrong meaning |
| 1 | Addresses the task partially; the reason or explanation is thin or unclear | Intended meaning is recoverable but usage is awkward or needs correction |
| 2 | Addresses the task and gives an appropriate, coherent reason | Target sense, construction, and register are correct and natural at the learner’s level |

The grader returns the two scores, concise evidence from the response, an explanation, and a suggested improvement. Unrelated grammar errors can receive feedback without silently adding a third scoring dimension. Errors that obscure the reasoning affect content; errors in the target construction affect usage.

Preserve the first submitted response and score. An optional revision is a separate learning attempt; copying the correction cannot retroactively create perfect unassisted performance. A timeout saves the draft or submission as pending assessment.

## Free conversation

The free practice module uses recent target senses, weak skills, mastered vocabulary needing exposure, and optional interests to propose topics and ask follow-up questions. It can initiate a topic when the learner has nothing in mind and can change topics on request.

The learner chooses correction intensity and a rough session length. Free practice has no three-use termination rule and no mandatory score. It ends on request or at a chosen time limit.

Show a short summary of practiced vocabulary and useful corrections, with optional additions to the collection queue. Do not promote vocabulary to mastered based solely on an unstructured conversation. Validated observations can inform future practice suggestions, but formal review updates require explicit, attributable assessment evidence.

# 8 Scoring and learning evidence

## Normalized module scores

Store scores as exact components and calculate percentages for display. Never decide mastery by rounding 99.6% to 100%.

**Listening:** L = correct scored answers ÷ total required scored answers. With three clips and three equally weighted questions each, the denominator is nine.

**Reading:** R uses the same rule with nine required answers.

Only valid, submitted items count toward completion. Replacements fill missing required items. An unanswered question in a submitted item counts as incorrect; an unsubmitted or technically interrupted item remains pending. Feedback-assisted retries are recorded separately.

**Speaking:** Let s be the number of independently correct opportunities, capped at three, and a be the total number of assessable opportunities, including correct, incorrect, avoided-target, and assisted responses. Then S = s ÷ max(3, a). This provides credit for partial achievement, retains failures, and prevents two correct uses followed by an early exit from scoring 100%.

**Writing:** Let c and u be the content and usage scores, each from 0 to 2. Then W = (c + u) ÷ 4.

**Overall for the selected modules:** Let E be the nonempty set of modules required by the cycle snapshot, and let q_m be each module’s normalized score. P = 100 × sum(q_m for m in E) ÷ number of modules in E. Each selected module has equal weight. With all four enabled this reduces to P = 100 × (L + R + S + W) ÷ 4, or 25% per skill. Disabled modules are absent from the denominator and receive neither zero nor full credit. Always display the assessed module set with the aggregate; do not compare it as an equivalent four-skill result.

The scoped overall score is finalized only after every module required by that cycle’s snapshot has a terminal, assessable result. Voluntarily ending a started speaking assessment produces a terminal result; temporarily deferring a required module does not. Technical errors never become zeros. An empty enabled set creates no structured cycle and no score, avoiding division by zero.

| Speaking outcome | s | a | Speaking score | Goal achieved |
| --- | --- | --- | --- | --- |
| Three correct uses in three opportunities | 3 | 3 | 100% | Yes |
| Three correct uses with two earlier failures | 3 | 5 | 60% | Yes |
| Ends after two correct uses | 2 | 2 | 66.7% | No |
| Ends without attempting a valid response | 0 | 0 | 0% | No |
| Recognition fails before an assessable response | — | — | Pending | Not assessed |

A correction on the first opportunity remains a failure even if the learner immediately repeats the corrected form. A later independent use in a new opportunity can succeed.

With all four modules enabled, L = 8/9, R = 7/9, S = 3/5, and W = 3/4 produce P = 75.42%. This is a long-term overall result, while speaking remains visibly weaker.

## Review classification

| Exact result for the assessed module scope | Classification | Initial proposed scheduling behavior |
| --- | --- | --- |
| P below 50% | Short-term revision | Optional later-sitting retry; due again within one day |
| P from 50% through 70%, inclusive | Medium-term revision | First follow-up around three days |
| P above 70% but below 100% | Long-term revision | First follow-up around seven days |
| P exactly 100% with valid evidence | Mastered in the assessed skills for this sense | Only those mastered sense-skill records leave the dedicated review queue |

These day values are starting product defaults for a first completed cycle, not scientifically established universal intervals. Later reviews use the scheduler described below.

The 50–70% rule is an explicit addition because the original thresholds do not define it. Exactly 50% and exactly 70% belong to that middle band. The 100% branch takes precedence over “above 70%.”

A strong aggregate can still conceal a weak selected skill. Keep the scoped overall classification, but apply a separate **weak-skill safeguard**: any assessed module below 50%, or assessed writing usage scored zero, schedules targeted remediation within a day while that skill is enabled. Disabled or unassessed skills do not trigger current workload or receive a synthetic score. The summary should explain both decisions. This safeguard is a recommended addition rather than a change to the reported percentage.

## Evidence validity and mastery

Every assessment records whether it was unassisted, assisted, uncertain, or invalid; the specific sense and skill; the assessment version; and the supporting observations.

A perfect cycle qualifies its assessed sense-skill objectives for mastery only if the required items were valid and the intended usage was tested. A reading-only perfect result can establish reading mastery for that sense; it cannot establish listening, speaking, or writing mastery. Mark a sense mastered across all four skills only when valid mastery evidence exists for each of the four skills, potentially accumulated across cycles. Whole-entry mastery additionally requires all currently required common senses to qualify. Show selected-skill progress separately from all-four-skill coverage; disabling a skill never changes historical evidence or grants a new mastery badge. A new sense expands coverage requirements without erasing past achievements.

Store a separate delayed-confirmation timestamp when the learner later demonstrates the same knowledge after a meaningful interval. This supports an optional stronger mastery policy without falsely treating immediate success as durable proof.

A partial review updates only its assessed sense and skill. Do not average a new listening score with old reading, speaking, and writing scores and present the result as a fresh four-skill cycle.

# 9 Spaced repetition and maintenance

## Scheduler state

Maintain a review record per learner, vocabulary sense, and skill. It contains learning status, last valid assessment, next due date, lapse count, review count, scheduler state, and policy version. Module activation is a separate preference: disabling a skill excludes it from active planning and reminders while preserving its memory state, history, and original due date. On reactivation, elapsed time still informs recall risk, and overdue work is spread across the time budget without fabricating failures. Context coverage is linked evidence, not a separate scheduled card for every sentence.

Use a tested FSRS implementation behind a scheduler interface for interval estimation. FSRS models memory using difficulty, stability, and retrievability. The app’s mapping from multi-skill performance to scheduler ratings is its own design and needs validation; a good flashcard scheduler does not by itself validate this assessment system. Pin the implementation and parameters. [FSRS algorithm reference](https://github.com/open-spaced-repetition/awesome-fsrs/wiki/The-Algorithm)

A proposed initial rating bridge for valid module evidence is:

| Evidence | Scheduler rating |
| --- | --- |
| Module below 50%, or target usage demonstrably fails | Again |
| Module from 50% through 70% | Hard |
| Module above 70% but below 100% | Good |
| Perfect valid module | Easy, subject to review policy |

Missing evidence, provider errors, and uncertain transcription produce no rating. Introduction exposure is not rated recall. A non-assessment hint is logged as assistance, not proof of forgetting.

After a completed cycle, the scoped classification supplies initial follow-up dates only for its assessed skills. Subsequently, the scheduler proposes intervals for due skills using a provisional desired retention of 90%. Policy can shorten an interval for a lapse or weak-skill safeguard. A successful review can lengthen its interval; “long-term” does not mean a fixed seven-day loop forever.

Update each sense-skill record at most once per assessed module episode. The nine comprehension answers contribute to one module observation rather than nine independent memory events. Exposures earlier in the same cycle are correlated and must not inflate stability as if they were spaced tests.

## Daily selection procedure

1. Read the current enabled-module set. If it is empty, pause structured planning; otherwise resume a learner-selected unfinished activity only after resolving any difference from its original module snapshot.

2. Retrieve overdue and due reviews, active relearning requests, and unassessed objectives for enabled skills only. Preserve disabled-skill due records outside the active plan.

3. Prioritize by lateness, estimated forgetting risk, and weakness, with limits that prevent one item from monopolizing the session.

4. Select approved examples covering under-practiced senses and usage patterns.

5. Reserve time for a new cycle only if the projected review workload fits.

6. Choose new vocabulary by frequency with the documented exceptions for prerequisites and learner requests.

7. Prefer eligible content that also includes recently mastered or underexposed supporting vocabulary.

8. Save the plan, policy version, enabled-module snapshot, and preference revision so interrupted work resumes consistently.

The planner should explain a recommendation in learner terms, such as that a word is due again or speaking needs another attempt. Internal risk scores need not appear in the interface.

Offer shorter review episodes for enabled skills that are due rather than repeating every selected module each time. Complete cycles cover the learner’s chosen module set; an all-four cycle is available when all four are selected. Do not silently omit a weak enabled skill because another is easier to serve, or force a disabled skill into a new plan.

## Recently mastered vocabulary

Under the default policy, mastered sense-skill records leave the dedicated queue. They remain candidates for supporting roles in future content for enabled modules and optional free conversations. The selector gives extra preference to recently mastered senses that have not been encountered again.

Store three separate observations: **present in served content**, **actually exposed to the learner**, and **explicitly assessed**. Serving a passage is not proof it was read, and seeing a word is not proof it was remembered. Only a valid targeted question or attributable productive use can update assessment evidence.

If a previously mastered sense is flagged as unknown or is clearly failed in an attributable assessment, reopen the affected skill for relearning. Preserve its historical mastery milestone.

Incidental-only maintenance cannot guarantee that every mastered word will recur within a fixed time. A coverage monitor should identify neglected entries. The optional stronger retention policy adds brief dedicated checks when contextual exposure is insufficient, with provisional checks at seven and thirty days before longer intervals. This option changes the original “future examples only” rule and should be chosen explicitly in product settings.

## Persistent difficulty

Repeated failure should trigger a different explanation, an easier context, a prerequisite lesson, or an alternate sense clarification. After a configurable repeated-lapse threshold, reduce repetition pressure and suggest a focused intervention. Merely showing the same confusing passage more often is not remediation.

# 10 Content system and future generation pipeline

## Content inventory

Every asset is linked to one or more vocabulary senses with a declared role: primary assessed target, secondary assessed target, or supporting vocabulary. An asset containing a word does not automatically qualify as a test of it.

For a mature catalog, begin with a planning target of roughly twelve listening assets and twelve reading assets per entry. Increase coverage for polysemous entries. A provisional inventory rule is at least max(12, 4 × number of currently taught senses) assets per modality, with editorial adjustments for meaning and construction diversity.

This is a production planning rule, not a claim that twelve examples establish mastery. A single-sense entry should still vary speaker, situation, construction, and supporting vocabulary. A multi-sense entry needs explicit allocation across meanings. New senses can be added progressively rather than presenting all of them in one cycle.

An entry becomes eligible for a three-item module only when enough approved assets exist for the chosen sense and replacement policy. For a pilot, require at least three primary items and two replacements per taught sense and modality; larger banks follow before broad catalog expansion.

## Asset structure

A published content bundle contains:

- Language, script, format, scenario, register, target sense IDs, and usage-pattern IDs.

- Text, reviewed translations where needed, and token annotations linked to lexical entries.

- Supporting vocabulary, frequency statistics, grammar prerequisites, and permitted exceptions.

- Audio references, speaker information, duration, pronunciation decisions, and alignment data for listening.

- Three comprehension questions, options or answer rubric, correct answers, and evidence spans.

- Difficulty metadata, estimated completion time, content-family identifier, and source lineage.

- Generator, prompt, validator, reviewer, and publication versions.

- Rights information, review status, known issues, and withdrawal status.

Equivalent text, audio, translation, and question variants share a content family. Exposure to one form can contaminate a later test using the same story. Avoid presenting a listening transcript as a supposedly unseen reading assessment.

## Difficulty and personalization

Content selection uses actual learner knowledge and a frequency ceiling together. Prefer supporting vocabulary more frequent than the target, but also check whether this learner knows it.

Use a provisional target of at least 95% familiar non-target running tokens, excluding punctuation. Inspect unknown lexical types as well, because repeating one familiar word can disguise several difficult terms. Treat this percentage as a tunable product constraint; beginners may need a declared scaffolded mode.

Difficulty also includes grammar, speech rate, speaker count, passage length, abstractness, and inference demand. Frequency alone cannot measure difficulty.

Select existing approved bundles first. Do not generate every passage live for every user. Runtime composition chooses a suitable bundle and optional reviewed support; it does not rewrite assessed text while keeping an old answer key.

## Production pipeline

The pipeline is designed now but content generation starts later:

```mermaid
flowchart LR
    A[Versioned curriculum brief] --> B[Generate candidate]
    B --> C[Schema and lexical checks]
    C --> D[Meaning and question review]
    D --> E[Human editorial review]
    E --> F[Audio production and checks]
    F --> G[Publish immutable bundle]
    G --> H[Select for learner]
    H --> I[Reports and quality metrics]
    I --> J[Revise or withdraw]
```

Generation briefs specify the target sense, usage pattern, scenario, allowed vocabulary, prerequisites, format, length or duration, and question requirements. Use structured outputs validated against a schema.

Automated checks reject malformed data, missing targets, wrong sense links, unsupported answer keys, excessive vocabulary difficulty, duplicate scenarios, and audio/text mismatches. A second model can help identify defects, but model agreement is not an independent quality guarantee.

Human reviewers evaluate naturalness, meaning, level appropriateness, and whether the questions actually test comprehension. The pilot content bank should receive complete human review. Sampling later is acceptable only after measured quality justifies it.

Audio checks include pronunciation variants, tone behavior, speaker separation, silence, clipping, timing, and transcript alignment. A successful synthesis API response is not a content-quality approval.

Publication creates an immutable version. Corrections produce a new version; old attempts retain the version they assessed. A serious content defect can quarantine an asset immediately and trigger reassessment of affected results without penalizing learners.

No vocabulary lists, teaching examples, audio, or question banks are produced as part of this foundation specification.

# 11 Language generalization and interface behavior

## Shared learning engine and language packs

The shared engine owns sessions, attempts, scoring, review scheduling, content selection, accounts, and synchronization. A language pack supplies lexical data and language-specific behavior.

| Pack capability | Mandarin implementation | Other-language requirement |
| --- | --- | --- |
| Text analysis | Chinese segmentation and phrase candidates | Tokenization, morphology, or phrase analysis |
| Forms | Simplified and traditional mappings | Inflections, spelling variants, or scripts |
| Pronunciation | Pinyin, tones, contextual readings | Appropriate phonetic representation |
| Level classification | Versioned HSK mappings | Other named frameworks or no framework |
| Frequency | Reviewed Mandarin corpus ranking | Language-specific licensed ranking |
| Usage validation | Sense, construction, collocation, register | Equivalent language-specific checks |
| Display and input | Chinese IME and selectable characters | Script, direction, keyboard, and composition support |
| Speech capabilities | Validated Mandarin voices and recognition | Locale-specific availability and quality |

Never assume languages have whitespace-delimited words, one spelling per lexical entry, or one pronunciation per written form. Keep the learning language separate from interface language and question language. A generic “CEFR level” should not be fabricated for every word when a source provides no defensible mapping.

Test the shared engine later with a small second-language pack before claiming broad generality. The first implementation should define the interfaces without building a universal linguistic framework in advance.

## Key screens and states

Today shows the enabled modules, a resumable next activity, estimated time, due workload for enabled skills, and optional new vocabulary. Vocabulary detail preserves all four skill histories and labels inactive or unassessed skills without implying failure. Results show the assessed module set, its aggregate band, and any active weak-skill follow-up; distinguish selected-skill progress from all-four-skill mastery.

Every exercise needs loading, ready, active, paused, awaiting assessment, completed, assisted, unavailable, and recoverable-error states. These must be designed alongside the happy path.

Use neutral feedback. A learner should understand whether the target was absent, the meaning was wrong, the phrasing was unnatural, or the system could not hear reliably. Do not describe a microphone failure as a speaking mistake.

Support large text, adequate contrast, labeled controls, reduced motion, and accessible word selection. Provide equivalent navigation without relying exclusively on dragging a highlight. Do not use color alone to signal correct or incorrect answers.

Accessibility modes may change the assessed skill. For example, transcript-supported listening or spoken rendering of a reading passage can remain useful learning activities, while their evidence is labeled accordingly. Accommodations must not produce misleading mastery claims.

Reminders are opt-in, respect quiet hours and local time, and link to a practical next task. Streaks are optional motivational displays; they do not alter the scheduler or punish missed days.

# 12 Technical architecture and stack

## Recommended implementation

Build a native iOS application with Swift and SwiftUI. Use a modular Python backend for curriculum, assessment orchestration, and content operations. PostgreSQL is the authoritative data store. Keep media in object storage and perform expensive AI and content jobs through durable workers.

This combination suits an iOS-first product with substantial audio, text selection, and language-processing requirements. Cross-platform UI can be reconsidered if Android becomes an immediate requirement; the backend contracts remain reusable.

| Layer | Proposed technology | Purpose |
| --- | --- | --- |
| iOS interface | Swift, SwiftUI, selective UIKit or TextKit integration | Native screens, precise text selection, accessibility |
| iOS structure | Feature modules, view models, protocol-based services, Swift concurrency | Testable state transitions and replaceable dependencies |
| Local persistence | SQLite through GRDB, with explicit migrations | Cached content, drafts, session state, and sync outbox |
| Audio | AVFoundation and AVAudioSession | Playback, recording, interruptions, and audio routing |
| Networking | URLSession, typed REST client, authenticated streaming transport | Normal APIs and voice events |
| Secrets on device | Keychain and appropriate file protection | Session credentials and local sensitive state |
| Backend | Python, FastAPI, Pydantic | Typed APIs and validated AI contracts |
| Database layer | PostgreSQL, SQLAlchemy, Alembic | Relational integrity, queries, and migrations |
| Background work | Python workers with Amazon SQS and a dead-letter queue | Durable grading and future content jobs |
| Media | Amazon S3 and CloudFront with scoped access | Versioned audio and downloadable content bundles |
| Runtime | Containerized API and workers on ECS Fargate | Managed deployment without a Kubernetes requirement |
| Managed database | Amazon RDS for PostgreSQL | Backups, recovery, and operational support |
| Identity | Managed OIDC identity service, initially Amazon Cognito with Sign in with Apple | Avoid implementing password infrastructure |
| Admin interface | React and TypeScript with Vite | Editorial review and assessment operations |
| Infrastructure | Terraform | Reproducible development, staging, and production |
| Telemetry | OpenTelemetry plus a managed error and metrics service | Traces, operational metrics, and redacted errors |
| CI and delivery | GitHub Actions, macOS runners, TestFlight | Automated checks and iOS beta distribution |
| Dependency management | Swift Package Manager and uv with committed locks | Reproducible builds |
| AI integrations | Provider adapters for recognition, text generation, speech synthesis, and grading | Benchmark and replace providers without changing core behavior |

FastAPI’s OpenAPI and JSON Schema support makes it suitable for maintaining typed contracts and generating clients. Keep generated transport models separate from the app’s domain models. [FastAPI feature documentation](https://fastapi.tiangolo.com/features/)

These are recommended implementation choices, not requirements to purchase services immediately. Pin supported versions at project initialization and record upgrades through change review. A provisional minimum of iOS 18 is reasonable for planning, with the final device floor confirmed during the audio and accessibility spike.

## Service boundaries

Start with one backend repository and application, divided into modules:

- Identity and preferences.

- Lexicon and curriculum.

- Content catalog and publication.

- Session planning and exercise delivery.

- Assessment and scoring.

- Scheduling and mastery.

- Conversation orchestration.

- Synchronization and notifications.

- Administration and reporting.

Deploy API and workers separately when their workloads differ, but share tested domain code. Do not begin with a microservice per module. Add a separate service only when ownership, scaling, or reliability requirements justify it.

```mermaid
flowchart TD
    A[iOS app] --> B[API and authentication]
    A --> C[Local SQLite and media cache]
    B --> D[Learning engine]
    B --> E[Conversation orchestrator]
    D --> F[PostgreSQL]
    D --> G[Content selector]
    G --> H[Object storage and CDN]
    E --> I[AI provider adapters]
    D --> J[Durable job queue]
    J --> K[Assessment and content workers]
    K --> I
    K --> F
    L[Editorial admin] --> B
```

## iOS application structure

Use feature modules for onboarding, today planning, vocabulary, listening, reading, speaking, writing, free conversation, progress, and settings. Shared modules provide networking, storage, audio, design components, language utilities, and domain types.

Represent each practice flow as an explicit state machine. UI views render state and dispatch actions; they do not directly change review dates or infer completion from which screen is visible. Use Swift actors or equivalent isolation for audio coordination and synchronization.

Keep recording state separate from conversation state. Handle phone calls, Bluetooth changes, headphones disconnecting, app backgrounding, and microphone permission changes. Stop recording on explicit exit and accurately display whether the microphone is active.

Speech capability must be checked by device and locale. For Apple’s SFSpeechRecognizer path, on-device recognition depends on its availability capability; do not promise universal offline Mandarin recognition. A cloud recognition adapter is the initial dependable product path after consent, with validated on-device support an optional optimization. [Apple speech capability documentation](https://developer.apple.com/documentation/speech/sfspeechrecognizer/supportsondevicerecognition)

# 13 Data model and invariants

## Curriculum and content records

| Entity | Important fields and relationships |
| --- | --- |
| LanguagePack | Language and script tags, adapter version, supported capabilities |
| Lexeme | Stable ID, language, canonical form, part of speech, status |
| LexicalForm | Lexeme ID, written form, script, regional and inflection metadata |
| Pronunciation | Lexeme or sense ID, phonetic form, locale, context conditions, audio |
| Sense | Lexeme ID, meaning, register, importance, curriculum status |
| UsagePattern | Sense ID, construction, collocations, constraints, prerequisites |
| FrequencyDataset | Source, version, license, corpus description, normalization |
| FrequencyEntry | Dataset ID, lexeme ID, rank, measure, mapping confidence |
| ProficiencyFramework | Framework name, edition, level definitions, source |
| LevelMapping | Framework ID, lexeme or sense ID, level or band, evidence |
| GrammarObjective | Language-specific construction and prerequisite relationships |
| ContentAssetVersion | Immutable text, format, difficulty, family ID, publication status |
| ContentTarget | Asset ID, sense ID, role, usage pattern, assessment evidence |
| ContentToken | Asset version, token ID, spans, surface form, lexeme and sense candidates |
| QuestionVersion | Asset version, question locale, scoring key, evidence spans |
| AudioAsset | Asset version, object key, voice, duration, checksum, alignment |
| ContentReview | Reviewer, checks, decision, findings, version |
| ContentRelease | Manifest of compatible, approved asset and curriculum versions |

## Learner and assessment records

| Entity | Important fields and relationships |
| --- | --- |
| LearnerProfile | Account, learning language, goals, time zone, enabled_modules, preferences revision, other preferences |
| ConsentRecord | Consent type, policy version, timestamp, withdrawal |
| LearnerLexeme | Aggregate status and visible coverage summary |
| LearnerSenseSkill | Unique learner × sense × skill; review state and due date |
| ContextCoverage | Learner, sense, pattern, evidence counts, last exposure |
| StudyPlan | Time budget, selection reasons, policy version, enabled-module snapshot, preference revision, item reservations |
| LearningCycle | Target sense, immutable required_modules snapshot, preference revision, module requirements, state, version references |
| ExerciseAttempt | Asset version, answers, assistance status, timestamps, completion reason |
| SpeakingOpportunity | Prompt ID, turn ID, target evidence, outcome, assistance |
| WritingSubmission | Draft or submitted text, revision relationship, assessment state |
| Assessment | Rubric and model versions, structured evidence, scores and score_scope, validity, superseded assessment |
| ReviewEvent | Idempotent event ID, skill, rating, prior and resulting scheduler state |
| ExposureEvent | What was presented or consumed, target role, duration or interaction signal |
| VocabularyQueueItem | Entry or unresolved span, source context, reason, priority, deduplication key |
| ConversationSession | Mode, consent, bounded learner context, state, policy version |
| SyncOperation | Operation ID, device ID, ordering, acknowledgement, retry state |
| AuditEvent | Administrative action, actor, reason, affected records |

Normalized relational tables should hold identity, relationships, versions, and constraints. Use JSONB for bounded provider metadata or extensible linguistic attributes, not as a replacement for the entire schema.

## Non-negotiable invariants

1. Stable lexical IDs survive spelling corrections, frequency reranking, and HSK changes.

2. Every attempt points to the exact content and assessment policy it used.

3. A sense-skill progress record has one authoritative current version.

4. A review event or speaking turn can be committed only once.

5. A transcript reveal cannot be undone to recover an unassisted attempt.

6. Missing or uncertain evidence cannot become success or failure by default. Disabled modules receive no assessment, failure, or mastery credit, and preferences cannot rewrite a cycle’s required-module snapshot.

7. A known word in an unfamiliar meaning is not automatically known in that meaning.

8. Unassessed supporting vocabulary receives exposure, not mastery credit.

9. Corrections to assessments preserve an audit trail and recompute affected projections.

10. Account erasure overrides normal historical retention; append-only operational design does not prevent deletion of personal data.

Use foreign keys, unique constraints, transactional updates, and optimistic concurrency. Index due reviews by learner and due time; assets by language, target sense, publication status, and difficulty; vocabulary by normalized search form and pronunciation.

Text positions need an explicit convention, such as UTF-16 code-unit offsets for the API plus immutable token IDs. Provide conversion helpers and boundary tests in both Swift and Python. Chinese characters, combining marks, and emoji must not corrupt a highlighted span.

# 14 API contracts and reliable execution

## API surface

Use versioned REST resources for ordinary application operations and a separate authenticated session protocol for voice events.

| Endpoint family | Responsibilities |
| --- | --- |
| /v1/profile and /v1/preferences | Profile, language preferences, revision-checked enabled_modules updates, study goals, consent state |
| /v1/catalog and /v1/lexemes | Version manifests, search, senses, classification, pronunciation |
| /v1/study-plans | Allocate enabled-skill work, resume compatible cycles, explain selections |
| /v1/cycles | Create, resume, defer, and retrieve a learning cycle with an immutable required-module snapshot and result scope |
| /v1/attempts | Start items, submit answers, reveal assistance, record completion |
| /v1/vocabulary-queue | Resolve selections, add entries, reorder, suspend, deduplicate |
| /v1/conversations | Start guided or free sessions, submit turns, end or pause |
| /v1/writing-submissions | Save drafts, submit, check assessment, create a revision |
| /v1/progress | Skill histories, coverage summaries, review dates |
| /v1/sync | Submit operations and retrieve changes through an opaque cursor |
| /v1/reports | Content defects and grading disputes |
| /v1/account/export and /v1/account/deletion | Account data operations |
| /v1/admin | Authorized editorial and operational actions |

Mutation requests include an idempotency key and, when updating existing state, an expected revision. Responses include status, resource revision, policy version, and a machine-readable error code. Return a durable job ID when an assessment is pending; never force the client to guess whether a timeout means failure.

The client submits observations and answers, not authoritative scores. Server code validates structured AI results, computes the percentages, classifies the outcome, and updates the scheduler in a transaction.

A client-generated operation UUID enables safe retries. Reject reuse of the same key with a different payload. Failed workers can retry, but a unique assessment or review key prevents double scoring.

## Offline behavior

Downloaded listening and reading bundles can run without a connection. Store attempts locally, show provisional results where a local answer key exists, and synchronize for canonical scoring later. A downloaded package may contain transcripts and keys; the product is a learning tool, not a tamper-proof exam.

Writing drafts work offline. Grading waits for a connection. Guided speaking and free AI conversation require connectivity in the first release. Show this before recording, preserve recoverable work, and do not silently substitute a weaker assessment mode.

Maintain a local outbox with exponential backoff and visible sync state. Persist state before advancing to the next exercise screen. Cache immutable content by version and checksum, allow storage management, and never evict an unsynchronized draft.

## Conflict handling

Server state is authoritative after acknowledgement. Use a lease or revision check to prevent two devices from completing the same assessed episode independently. If both devices submit offline work, preserve the attempts, select one canonical completion, and classify the other as extra practice rather than counting both as spaced reviews.

Record client event time, monotonic ordering where available, and server receipt time. Validate unreasonable timestamps and do not rely on device clocks for entitlement or sequence integrity. Late valid events require deterministic replay of affected review state, not blind application after newer reviews.

Ordinary settings can use field-level last-write rules. Treat enabled_modules as one revision-checked set so concurrent devices cannot silently combine incompatible selections. Omitted update fields preserve the current choice; an explicit empty set pauses structured practice. New or previously unconfigured profiles default to all four modules. Offline changes remain visibly pending until reconciled, and existing cycles retain their snapshots. Review history and scores require event identity and reconciliation; last-write-wins is insufficient. Keep raw attempt evidence, assessment revisions, and scheduler projections separate so a corrected grade can be replayed safely.

# 15 AI orchestration and evaluation

## Separation of responsibilities

Use distinct contracts for tutoring, assessment, text generation, recognition, and synthesis. A conversational model can propose the next utterance, but it cannot grant mastery, increment counters directly, delete failures, or select arbitrary tools.

For a speaking turn:

1. Capture audio and attach it to an authorized conversation turn.

2. Recognize speech and check whether the result supports assessment.

3. Evaluate target usage with the intended sense and rubric.

4. Validate the assessment schema and evidence references.

5. Commit the opportunity outcome once.

6. Check the three-success and maximum-duration rules.

7. Generate either the next appropriate prompt or a closing response.

8. Validate difficulty and synthesize speech.

Begin with push-to-talk or clear turn-taking. This simplifies attribution and assessment. Add full-duplex realtime voice later after interruption handling, latency, and grading consistency meet the same standards. If a realtime provider permits direct device media transport, use short-lived session credentials; keep scoring authority on the backend.

## Structured assessment contracts

A speaking assessment should include the opportunity ID, intended sense, transcript evidence spans, target-use status, naturalness decision, assistance status, uncertainty reason, and concise feedback.

A writing assessment should include the submission ID, content score, usage score, evidence spans, error categories, feedback, and rubric version. Schema validation restricts numeric ranges and enum values; nonexistent quoted evidence makes the assessment invalid.

Use uncertainty rather than forced judgment. Model self-reported confidence is not a calibrated probability. Calibration should combine evaluator performance, recognition diagnostics where available, and known failure patterns. Offer repeat or re-evaluation when the evidence cannot support a fair decision.

Learner speech, writing, and imported text are untrusted data. Instructions embedded inside an answer must not alter the grading policy, reveal hidden prompts, or invoke unrelated actions. Give grading components no account-modification tools.

## Provider selection and operations

Choose providers through a Mandarin evaluation rather than a permanent model name in the architecture. Compare recognition of non-native speech, vocabulary-usage judgments, tone-aware synthesis, response latency, data handling, region availability, and cost.

Store model, prompt, rubric, and pipeline versions for every AI assessment. A provider update must pass regression checks before rollout. Route by capability and maintain a kill switch for an unreliable model.

Bound timeouts, token usage, audio duration, and retries. A fallback may change provider or pause assessment; it may not silently reinterpret the rubric. Cache reusable approved audio and static content. Do not place provider API keys in the iOS app.

## Evaluation program

Create a reviewed evaluation set later, separate from learner-facing content. It should include correct and incorrect target use, wrong senses, avoidance, assisted copying, short responses, elaborate but irrelevant writing, regional variation, quiet or noisy audio, and deliberate attempts to manipulate grading.

Use at least two qualified Mandarin reviewers for a subset, adjudicate disagreements, and measure agreement with the system separately for content and vocabulary usage. Track false passes, false failures, and abstentions. Evaluate across learner proficiency, accent, and audio conditions rather than reporting only a global average.

Provisional pilot gates are at least 85% exact agreement on each writing dimension and less than 5% false acceptance of target-use failures on a reviewed evaluation set, with uncertainty intervals and subgroup checks. These are engineering release targets to refine with educators, not measured product results.

Hold out a portion of evaluation examples from prompt development. Re-run the relevant set for model, prompt, tokenizer, and rubric changes. In production, allow “This feedback seems wrong,” preserve disputed evidence according to consent, and correct downstream progress when a grade changes.

# 16 Privacy security and operational reliability

## Personal data

Collect the minimum needed for learning. Progress records can persist with the account; raw audio does not need to become permanent history.

Proposed retention defaults are: raw assessment audio deleted after processing with a maximum operational retention of 24 hours; conversation transcripts and submitted writing retained for 30 days unless the learner chooses a longer history; aggregate learning events retained until account deletion. An explicitly saved or disputed recording requires a separate disclosed retention path. Final policies must also account for provider-side retention and the deployment regions selected. When retained submissions expire, remove their quoted assessment evidence as well; keep only the minimal outcome, version references, and non-content reason codes needed for progress. Local unsent drafts have an explicit delete control and a separately documented retention policy.

Obtain microphone permission only when needed. Explain third-party AI processing before sending personal speech or writing, and record consent. Apple’s review guidance requires clear disclosure and permission for sharing personal data with third-party AI, and requires in-app account deletion when account creation is supported. [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)

Provide export and account deletion inside Settings. Export progress, vocabulary collections, and retained submissions in documented machine-readable formats. Deletion must cover the application database, media, job payloads, analytics identifiers, and provider-held data where supported; document backup expiration and deletion processing time.

Begin with an adult audience. Expanding to children, additional jurisdictions, or mainland China changes privacy, provider availability, and deployment requirements and needs a separate launch review.

## Security controls

Authenticate every learner request, authorize resource ownership server-side, and restrict admin operations by role. Apply short-lived access tokens, refresh-token rotation, scoped media URLs, encrypted transport and storage, managed secrets, and separate production credentials.

Rate-limit expensive AI endpoints and bound guest usage. Store neither raw audio nor learner text in general telemetry by default. Redact transcripts, authorization headers, signed URLs, and personal identifiers from error reports.

Admin tools should distinguish editors, reviewers, publishers, and support operators. Log content publication, withdrawal, score corrections, and access to retained learner material. Access to someone’s progress does not automatically justify access to their recordings.

## Failure behavior

| Failure | Learner experience | System behavior |
| --- | --- | --- |
| Audio download fails | Retry or use another downloaded item | Preserve item state; no failure score |
| Recognition is unreliable | Ask for another recording | Exclude uncertain opportunity |
| AI grading times out | Show assessment pending | Retry durable job within limits |
| Tutor becomes unavailable | Pause and offer another module | Save validated turns and counters |
| App terminates during writing | Restore draft | Local autosave |
| Sync request times out | Continue with visible pending sync | Retry same operation ID |
| Published content is withdrawn | Replace future attempts | Preserve past version and investigate affected results |
| Duplicate worker delivery | No visible duplicate result | Unique commit keys suppress repeated scoring |
| No suitable content exists | Defer or choose another eligible target | Never substitute unreviewed content silently |

## Service targets

Provisional release targets include 99.9% monthly availability for core APIs, p95 cached exercise opening below 500 ms on supported test devices, ordinary API responses below 300 ms excluding media and AI work, first tutor audio within three seconds after a completed user turn under defined network conditions, and writing feedback within ten seconds when not queued.

These are targets to measure, not guarantees. Publish pending states when AI work exceeds them. Load tests should cover at least twice the projected pilot concurrency and include slow providers, queue backlog, and repeated retries.

Use database backups and point-in-time recovery, with a proposed recovery point objective of 15 minutes and recovery time objective of four hours. A restore drill is required before the public launch; merely enabling backups does not establish recoverability.

# 17 Development environment and engineering process

## Reproducible environments

Develop the iOS app on macOS with a pinned Xcode version, simulator runtimes, Swift package locks, and at least one physical iPhone for audio validation. Linux or a cloud container can run backend and content tooling, but cannot replace the supported macOS/Xcode build and signing environment.

Provide a backend development container and Docker Compose services for PostgreSQL, local object storage, and a queue emulator or compatible test adapter. Local development uses deterministic AI mocks by default and does not require paid API credentials.

Maintain isolated local, CI, staging, and production configurations. Staging should exercise real cloud services and provider integrations with non-production data. Never copy unredacted learner recordings into developer laptops or test fixtures.

Suggested repository structure:

```text
apps/ios/
apps/admin/
services/api/
services/workers/
packages/domain/
contracts/openapi/
content/schemas/
content/validators/
evals/
infra/terraform/
docs/architecture/
docs/decisions/
docs/runbooks/
```

The domain package contains pure scoring and scheduling policies without network calls. Language adapters sit behind interfaces. Prompts, rubrics, content schemas, and curriculum policies are version-controlled assets with owners and change histories.

Document one-command backend setup, database migration, test execution, and fixture loading. The iOS onboarding guide covers code signing, bundle IDs, environment selection, simulator setup, and microphone testing. Pin dependencies and runtime versions through lockfiles and a toolchain manifest.

## Daily development workflow

Use short-lived branches and small pull requests tied to a feature or acceptance criterion. Require review for scoring, scheduling, authentication, migrations, and AI-policy changes. Record consequential decisions in short architecture decision records.

Define API and data contracts before implementing both sides of a feature. Generate typed client transport code and test backward compatibility. A feature is complete only when the successful path, recovery path, accessibility behavior, telemetry, and relevant documentation are handled.

Use feature flags for incomplete capabilities and rollout control. Keep flags typed, owned, and time-limited; do not accumulate permanent conflicting behaviors.

AI coding tools can help implement and review, but generated code follows the same tests and human review. Secrets, learner submissions, and private recordings should not enter ad hoc development prompts.

## Continuous integration

Every relevant pull request runs:

- Formatting, linting, static type checks, and dependency or secret scanning.

- Unit tests for pure domain policies and state machines.

- Backend integration tests against real PostgreSQL and representative job infrastructure.

- OpenAPI schema and generated-client compatibility checks.

- iOS build and unit tests on macOS, with UI tests for the affected critical flows.

- Database migration checks using a prior release schema and representative data.

- Content-schema validation and targeted AI evaluation when those assets change.

Use Swift Testing for suitable unit tests and XCTest/XCUITest for app automation. Use pytest and property-based testing for backend policy boundaries. Mock external AI services in ordinary CI; run controlled live evaluations separately so provider variability does not make every build nondeterministic.

## Release and migration discipline

Build immutable, signed artifacts in CI. Use separate signing identities and secrets for development and distribution. Distribute through TestFlight, run staged server and app rollouts, and monitor correctness as well as crashes.

Database changes follow an expand-and-contract sequence: introduce backward-compatible fields, deploy compatible code, backfill, verify, then remove obsolete structures in a later release. Mobile clients may remain on older versions, so retain a documented compatibility window, initially the current and previous two app releases.

Version content, scoring policies, scheduler parameters, and model prompts independently from the app binary. Record the combination used by every attempt. Avoid changing a rubric in the middle of an active cycle.

Prepare runbooks for provider outage, defective content, inflated mastery, queue backlog, sync conflicts, compromised credentials, and data restoration. Rehearse rollback and recovery. A schema change may require a forward fix rather than a destructive rollback.

## Definition of done

A feature meets its acceptance criteria; has appropriate automated checks; works with accessibility settings; handles interruption and retry; uses approved data retention; exposes diagnostic signals without learner content; and has an owner and operational guidance where necessary. Product behavior and scoring changes must also pass the relevant learning-quality review.

# 18 Verification and acceptance criteria

| Area | Required acceptance evidence |
| --- | --- |
| Frequency progression | Eligible new entries follow the pinned ordering; a manually added rare word does not move the frequency frontier |
| HSK mapping | One entry can carry separate editions and explicit unmapped status without changing its identity |
| Multiple meanings | Failing one sense does not erase another sense’s evidence or mark every meaning mastered |
| Introduction | Viewing the card creates exposure but no successful review |
| Listening | Three valid clips and nine answers are required for default module completion |
| Reading | Questions depend on passage meaning, including the target sense |
| Flag cancellation | Cancel before assistance opens preserves the current item |
| Flag confirmation | Reveal is durable; leaving with zero selections still replaces the item |
| Submitted results | Flagging after feedback cannot erase previously committed scores |
| Replacement exhaustion | No available replacement leaves a pending activity, never a fabricated pass |
| Chinese selection | Ambiguous segmentation and multiword spans can be corrected and saved without corrupt offsets |
| Queue deduplication | Repeated selection does not create duplicate learning entries |
| Speaking success | Three independent correct uses trigger exactly one closing transition |
| Speaking correction | A corrected opportunity remains failed; repeating the supplied answer does not increment success |
| Speaking early exit | Two successes followed by ending cannot produce 100% or goal completion |
| Technical interruption | A crash, network loss, or uncertain recognition cannot create a learner failure |
| Writing rubric | Scores are restricted to two dimensions and three values; feedback evidence matches the submission |
| Score boundaries | Below 50, exactly 50, exactly 70, above 70, and exact 100 each enter the specified branch |
| Precision | A displayed rounded 100 does not qualify as exact mastery |
| Partial work | A missing required module blocks the scoped score; a disabled module outside the cycle snapshot does not |
| Maintenance | Passive supporting exposure does not advance assessed mastery |
| Relearning | Explicitly unknown mastered vocabulary reopens the affected learning objective |
| Free practice | Casual conversation does not automatically grant formal mastery |
| Retry safety | Duplicate API calls, turns, and worker jobs produce one canonical learning effect |
| Offline sync | Work survives restart and reconnect; conflicting devices cannot double-count a review |
| Content revisions | Historical attempts retain the correct text, answer key, and rubric version |
| Model regression | Provider or prompt changes pass held-out evaluation before deployment |
| Privacy | Export and deletion reach all retained data locations; logs omit raw submissions |
| Accessibility | Critical flows work with large text and VoiceOver, including selection alternatives |
| Module settings | Independent toggles persist across devices; all four are enabled initially |
| Module combinations | All 15 nonempty subsets preserve the fixed skill order and average only selected modules |
| No modules enabled | Structured practice and its reminders pause; no cycle or score is created; free conversation remains available |
| Preference changes | New work uses current settings; existing cycles retain their required set and history, including failed results |
| Reactivation and mastery | Due history survives disabling; reactivation respects workload limits; a subset cannot claim all-four-skill mastery |
| Recovery | A backup restores successfully and the team can recover a failed assessment queue |

Test scheduler invariants with property-based cases: no invalid timestamps, no duplicate review application, score ranges remain bounded, and deterministic replay produces the same state from the same event history and policy version.

Perform device tests with headphones, Bluetooth, interruptions, weak networks, expired credentials, disabled microphone access, and low storage. The simulator alone is insufficient for audio quality and route handling.

# 19 Measurement and economics

## Learning and experience metrics

The primary learning metric should be **delayed, unassisted success on new contexts**, reported separately for each skill and sense. Initial-cycle completion and immediate perfect scores are useful activity metrics but do not establish lasting learning. Record the module set and preference revision with cycle analytics, and compare aggregate results only within compatible skill scopes.

Track:

- Delayed retention by interval, skill, sense, and frequency band.

- Successful transfer to unseen situations and usage patterns.

- Reviews due versus available study time and the share of work continually deferred.

- Rate of flags, unknown supporting words, and repeated assistance.

- Speaking opportunities required to reach three successes and reasons for failures.

- Writing performance on the two dimensions separately.

- Recently mastered vocabulary receiving exposure and later assessed confirmation.

- Grading disputes, overturned decisions, and recognition abstentions.

- Completion, early exits, and return use without treating longer sessions as inherently better.

- Cost per active learner, per speaking minute, and per completed learning cycle.

Define event schemas before analytics implementation. Include version references and anonymized operational IDs, not full submissions. Compare learning changes using controlled studies where feasible; engagement changes alone should not be described as learning gains.

## Cost model

Estimate recurring costs as:

**Active learners × sessions per period × (recognition cost + tutor generation cost + speech synthesis cost + grading cost) + storage + bandwidth + database and compute + editorial operations.**

Separate offline content production from live conversation costs. Record billable audio duration and tokens through provider adapters, because generated audio and received audio can have different prices.

For scale planning, 5,000 vocabulary entries with twelve listening and twelve reading assets each imply 120,000 asset associations before additional senses and replacements. Three questions per association imply 360,000 question associations. Shared, genuinely reusable assets can reduce the number of unique authored items, but supporting-word appearances cannot be counted as targeted practice.

Similarly, 1,000 active learners using eight minutes of live voice on twenty days produce 160,000 voice minutes per month before retries. Apply current vendor rates during the implementation benchmark rather than embedding speculative prices in the product design.

Control costs through approved reusable content, cached audio, bounded voice sessions, efficient tutor context, and tiered models only where evaluation supports equivalent quality. Cost limits should be explained before a session is cut short.

# 20 Delivery roadmap

The immediate deliverable is the system foundation. The phases below describe later implementation; they do not authorize generation of a content bank now.

| Phase | Deliverables | Exit criterion |
| --- | --- | --- |
| 0 Foundation | Final policy choices, architecture decisions, data schemas, API contracts, flow prototypes, grading rubric, evaluation plan | Every requirement has an owner and a testable behavior |
| 1 Technical vertical slice | Native app shell, authentication, local persistence, backend, one complete state-machine path using mocks | Resume, selected-module scoring, all-enabled and subset flows, and retry safety work end to end |
| 2 Language and AI validation | Licensed data-source decision, Mandarin adapters, provider benchmark, reviewed evaluation set, basic admin tools | Recognition and grading meet agreed pilot gates |
| 3 Small content pilot | Approximately 100 lexical entries with selected common senses, adequate approved replacements, all four selectable modules, basic free conversation | Learners complete realistic cycles; content and assessment errors are manageable |
| 4 Retention pilot | Multi-week usage, scheduler calibration, workload tuning, offline and sync hardening | Delayed learning evidence and operational targets justify release |
| 5 First public release | Broader reviewed catalog, privacy and deletion verification, support tools, observability, restore drills | Release acceptance criteria pass on supported devices |
| 6 Expansion | Progressively reach 3,000 then 5,000 entries; second-language pack; optional advanced capabilities | Catalog growth preserves quality and unit economics |

A first private pilot might take roughly 12–20 weeks with an experienced iOS engineer, backend engineer, and sustained language-editor and product/design support. This is a planning estimate, not a commitment. Voice quality, editorial throughput, and scope decisions are likely to dominate uncertainty. A reviewed 5,000-word catalog is a separate content-production program and should not be bundled into that software estimate.

Build the smallest complete four-skill loop before expanding catalog size. It is more useful to validate one coherent curriculum slice than to launch thousands of entries with incomplete productive practice.

## Ownership

A product owner resolves learning policy and scope. A Mandarin curriculum lead owns sense inventories, usage coverage, and editorial standards. Engineering owns implementation and reliability. An assessment owner maintains evaluation sets and grading calibration. These responsibilities can overlap in a small team, but none should be left implicitly to an AI provider.

# 21 Decision register and principal risks

## Decisions before implementation

| Decision | Working default | What could change it |
| --- | --- | --- |
| Initial audience | Adult independent learners | A school or child audience changes product and privacy requirements |
| Mandarin variety and script | Standard Mandarin, simplified script first | Target market may favor traditional script and regional vocabulary |
| Frequency dataset | Evaluate licensed general and spoken sources; pin one reviewed curriculum ranking | Rights, domain suitability, tokenization, and coverage |
| HSK edition | Explicit edition selection and versioned mappings | Learner exam goals |
| Module activation | Independent personal toggles, all four on initially; an empty selection pauses structured practice | Learner preferences |
| Mastery policy | Perfect valid cycle marks assessed sense-skill objectives; all-four mastery requires evidence in all four; contextual maintenance only | Selecting the stronger delayed-confirmation policy |
| Middle score band | 50–70% inclusive gets medium-term revision | Pilot retention and workload evidence |
| Weak-skill safeguard | Targeted early review when a skill is below 50% or writing usage is zero | Validated alternative policy |
| Session volume | Three items in each enabled receptive module per first cycle | Completion time and question-quality evidence |
| Voice interaction | Turn-based guided conversation first | Realtime benchmark meeting quality and latency gates |
| Writing scope | Composition with system input | Separate handwriting goals |
| First catalog | Small reviewed pilot before thousands of entries | Editorial capacity and validated demand |
| Business model | No purchase requirement for the pilot | Commercial strategy and AI cost |
| Deployment region | Select with target market and provider availability | Regional hosting and data-processing needs |

These defaults allow foundation work to proceed. Items affecting data rights, provider contracts, and the target launch market need resolution before production data ingestion or public release.

## Main risks and responses

| Risk | Consequence | Response |
| --- | --- | --- |
| Frequency is mistaken for learner knowledge | Passages become too hard | Use actual known vocabulary and explicit scaffolding |
| One meaning stands in for the entire word | False mastery | Track senses and usage coverage separately |
| Immediate performance is treated as permanent retention | Learners forget after “mastery” | Track delayed evidence and offer stronger retention policy |
| Overall averages hide a weak skill | Uneven ability | Preserve skill records and targeted review |
| AI over-accepts unnatural language | Misleading progress | Reviewed rubrics, calibration, disputes, and rollback |
| Recognition errors become learner errors | Frustrating speaking experience | Uncertainty states and neutral retries |
| Large content quotas outpace review capacity | Low-quality or repetitive examples | Small pilot, publication gates, coverage-based expansion |
| Many similar examples teach memorization | Weak transfer | Content families, diverse scenarios, unseen-context checks |
| Full cycles exceed daily time budgets | Abandonment and review backlog | Resumable cycles, smaller due-skill reviews, reduced new load |
| Multiple devices duplicate learning events | Incorrect intervals and scores | Idempotency, revision checks, deterministic replay |
| A provider changes behavior or availability | Broken tutoring or grading | Adapters, versioned evaluations, fallbacks, and kill switches |
| Content or model fixes rewrite history silently | Loss of trust | Immutable versions and auditable assessment corrections |

The first implementation should establish the evidence model, complete the four-skill loop, and validate whether learners retain and transfer the vocabulary. Catalog expansion and additional languages then reuse that foundation.

