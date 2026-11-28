# Deterministic learning engine

Implementation baseline: product v1.1 §§4–9, 13–14, 18; packages CORE-01/02/03, pure CORE-04 transitions, PLAN-01/02/03. Contract 1.0.0 input types are imported, never redefined. PostgreSQL transactions and authorization belong to the backend.

`packages.learning` is the public API. Models are Pydantic objects with `model_dump(mode="json")` / `model_validate(...)` for persisted projections. No function accesses the network, database or ambient clock. Every time-bearing operation receives an aware timestamp and normalizes comparisons to UTC.

## Module scoring and cycles

- `new_cycle(id, sense_id, preferences)` copies ordered selected skills and preference revision. An empty set returns `None`.
- `score_receptive(skill, items)` requires three canonical unassisted submitted items, distinct families, and three boolean/None answer outcomes each. None in a submitted answer counts incorrect; missing submissions stay pending. Assisted and extra-practice items never overwrite committed slots.
- `score_speaking(outcomes, terminal=False)` stays pending until a canonical terminal state. Terminal numerator is independent successes capped at three; denominator is `max(3, assessable_count)`. Uncertain/invalid opportunities are excluded.
- `score_writing(content, usage, validity)` validates exactly two integer dimensions in 0–2. Uncertain results stay pending.
- `finalize_cycle(cycle.required_modules, results_by_skill)` returns `None` until each required result is terminal and assessable. Exact integer components determine the aggregate, never rounded percentages or current preferences. A perfect assisted/untested result cannot qualify for mastery.
- `resume_cycle` requires an explicit original-scope continuation or incomplete-stop decision when preferences differ. `next_module` respects the stored order.
- `reveal_assistance`, `submit_receptive`, and `replacement_attempt` provide irreversible reveal and first-answer transitions for the backend transaction. Replacement limit is two; seen content families cannot be fresh evidence.
- `SpeakingSession` retains submitted and effective outcome ledgers. Correction copying/repeated utterances become assisted opportunities without breaking duplicate-request idempotency. Three successes, eight assessable opportunities, voluntary end, or an eight-minute active-time limit close exactly once. Technical failure pauses.

## Scheduling, corrections and mastery

`ReviewObservation` identifies a learner × sense × skill episode, its result, original occurrence time, server receipt time and policy. For a first completed cycle, the backend passes `initial_cycle=True`, the finalized scoped `cycle_classification`, and `mastery_qualified=skill in cycle_result.mastered_skills`. The backend computes that qualification; never accept it from an app or AI response.

`apply_review(state,event)` supports new chronological events. A late event or grade correction raises `ReplayRequired`; retrieve the complete retained event history and call `replay_review_events(events)`. Replay rejects conflicting payload reuse, malformed correction lineage, cross-objective events and unsupported policy versions. The earliest server-accepted episode is canonical; a later duplicate device attempt is extra practice. Corrections reference the previous event, increase its revision, and retain original occurrence time. They replace its effect during replay without erasing the audit trail.

FSRS is pinned to **6.1.1**, with the 21 parameters explicitly recorded in `scheduler.py`, desired retention 0.9, and fuzzing disabled. First-cycle due dates use the scoped 1/3/7-day product bands. Weak modules and zero writing usage receive an interval no longer than one day. Subsequent reviews use FSRS. Distinct same-day episodes use FSRS's short-term update behavior; the nine answers in one module cause one observation. Exposure does not call the scheduler.

Mastered objectives leave the dedicated queue but retain the FSRS card, original milestone and subsequent history. Explicit unknown flags reopen due work without inventing a failed assessment. Attributable failures reopen mastery. Disabled skills are filtered only by planning/reminders; their due dates and memory state remain intact. Re-enabled work is budgeted, never converted into invented missed-attempt failures.

A provisional meaningful delayed-confirmation interval of **seven days** is explicit in policy 1.1.0. Confirmation requires valid perfect evidence in a new content family, separate from immediate mastery. This is an implementation choice for reporting and does not introduce dedicated maintenance reviews under the default policy. It requires calibration during the real learning pilot.

## Planning and progress

`build_plan(preferences, now, reviews, candidates, unfinished, ...)` returns the enabled snapshot, preference revision, budget, due workload, ordered work, mismatch decisions and deferral reasons. Reviews precede eligible unfinished cycles and new frequency-ranked senses. A short sitting may reserve part of a longer cycle, with both allocated and total remaining duration shown. At most two due objectives for one sense are allocated per sitting. Candidates must use one pinned frequency dataset/version and approved inventory for selected skills only (five receptive assets or one productive task). New collected vocabulary is limited to 20% of historical plus planned introductions; a rare collected entry never advances frequency coverage. Selected recently neglected support senses are included as contextual maintenance.

The caller supplies current review objectives and content inventory from the approved-content service. The planner defers due objectives lacking an approved asset for that skill; withdrawn or unavailable content does not become invented practice. Selection never constitutes exposure: `context_coverage` separately counts served, consumed, and explicitly assessed events. `sense_coverage` and `entry_mastered` distinguish current selected skills, all four skills, common-sense coverage and delayed evidence. An empty selected scope is never vacuously mastered.

`diagnostic_summary` estimates only enabled, unassisted objectives and prerequisite recommendations. It creates no learning or mastery state. `should_remind` requires opt-in, an acknowledged preference revision, an enabled due skill and local time outside quiet hours.

## Validation and integration limits

Executed in Linux with Python 3.12: `pytest tests/learning -q` (52 passed); `ruff check packages/learning tests/learning` (pass); `mypy packages/learning --follow-imports=silent` (pass). Coverage includes all 16 module selections, exact boundaries, the 75.42% product example, assisted replacement, duplicate/corrected speaking retries, retained failures, FSRS replay/permutations/corrections, timezone handling, disabled/re-enabled history, budgets, coverage and diagnostics.

These checks establish pure rules only. Backend transaction/uniqueness enforcement, authentic content quality, reviewed AI evidence, iOS UI/accessibility, and live retention efficacy require their respective integration gates. No paid/live AI or human Mandarin review was performed for this package.

## Conservative starting-knowledge estimates

`estimate_starting_knowledge(responses, enabled_modules, self_report, contexts=..., start_from_zero=False)` interprets scored diagnostic responses with their immutable sense/family context. It returns a serializable `DiagnosticRecommendation`, per-skill tentative estimates, a scaffolded or standard foundation recommendation, prerequisite suggestions, and explicit uncertainty. A single observed context is always labeled tentative. Returning-learner self-report changes the suggested confirmation step but grants no knowledge. A perfect response can tentatively identify only its observed sense-skill, never a frequency band; incidental prerequisites are never declared known. Only explicitly tested prerequisites can become tentative familiarity suggestions. These estimates may inform scaffolding and prerequisite recommendations, but cannot bypass content approval, advance the frequency frontier, mutate scheduler state or grant mastery. Start-from-zero and empty-selection paths ignore prior diagnostic credit.

## Persistent difficulty and selected curriculum bounds

The provisional intervention threshold is three consecutive valid `Again` ratings. `consecutive_lapses` is separate from historical `lapse_count`; uncertain, passive and disabled periods do not change it, and a valid non-Again rating resets it. At the threshold, the next due date is exactly one day after the assessment: this reduces minute-scale repetition while still meeting the weak-skill maximum interval. The planner marks the work as an intervention and limits that sense to one allocation in the sitting. The content service must prefer approved scaffolded/easier alternatives or show an explicit unavailable-intervention state; changing the recommendation cannot grant a successful score. Older serialized states default the new counter to zero; replay of retained canonical events restores its exact value. These parameters require pilot calibration.

Automatic introductions obey the selected frequency goal. Explicit learner-collected vocabulary remains a bounded exception, and previously learned due objectives are still reviewed even when their rank lies beyond a subsequently reduced goal. Already assessed imperfect objectives do not re-enter as new introductions; a genuinely unassessed re-enabled skill can still create a new selected scope. Due review inventory matches the actual episode contract: five approved receptive assets (three plus two replacements), or one productive task.
