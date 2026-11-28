# Specification review — SPEC-001

Reviewed the complete repository snapshots of **Product and engineering specification v1.1, 4 November 2026** (1,051 lines) and **Implementation plan v1.1, 4 November 2026** (933 lines). Their source Pages are [product](https://chatgpt.com/space/page_63fd7472194c819183b5c0473e283f09) and [implementation](https://chatgpt.com/space/page_1904752210408191a9e41a88e1fb9742). This is an independent model requirements review, not human editorial approval.

## Scope decision evidence

The documents establish a **small reviewed pilot**, described as **approximately 100 lexical entries with selected common senses** (Product §20, Implementation §5 Stage 6). Implementation says: “The editorial owner sets the actual pilot size based on approved inventory and replacement coverage.” Neither document supplies an exact production entry manifest, selected source ranking, selected HSK edition, or final lexical count. Product §4 lists 3,000, 5,000, and 10,000 as possible curriculum targets; Product §20 and Implementation §5 Stage 7 place 3,000/5,000 after the pilot as expansion milestones.

Consequently, an exact 3,000-entry production scope is **not already selected by these documents**. If the coordinator interprets the approximate pilot as insufficiently concrete for the user's fallback condition, the current user's 3,000-entry default is a new explicit workstream assumption and should be recorded as such. It must not be described as the previously agreed pilot or the completion of a 10,000-entry curriculum. The approximate pilot evidence should remain visible in the scope decision record.

The original specifications defer content generation because they were planning documents. The current user expressly authorizes research and written content production, so that earlier deferral does not block this workstream. Audio production remains excluded by the user.

## Quantities and substantive reconciliations

| Requirement | Specification | Current production requirement |
| --- | --- | --- |
| Receptive bank per entry/modality | Approximately twelve; provisional `max(12, 4*S)` (Product §10) | User strengthens to `max(12, 5*S)` and at least five per sense |
| Default cycle per receptive module | Three items, three questions each (Product §§5–6) | Unchanged; nine answers per module |
| Replacement readiness | Three primary items plus two replacements per taught sense/modality (Product §10) | At least five distinct eligible families per sense; exposed variants cannot be fresh replacements |
| Listening length | Normally 15–30 seconds (Product §6) | Written estimate with explicit speaking rate; actual duration unverified until audio exists |
| Introduction | Selected sense, form, pronunciation, one contextual example (Product §5) | At least one per taught sense; pinyin and English translation added explicitly by user |
| Guided speaking | One conversation per first cycle; three independent successes (Product §§5,7) | Three distinct briefs per taught sense; application owns counts and ending |
| Writing | One reasoned task per first cycle, two dimensions 0–2 (Product §§5,7) | Three distinct prompts per taught sense, hidden reference responses and variation guidance |
| Free conversation | Proactive, recent-learning-informed, optional corrections, no mandatory score or three-use rule (Product §7) | Bounded reusable topic and feedback collection; size must be fixed in manifest |
| Human review | Full pilot bank; later sampling only after measured quality justifies it (Product §10) | Authored/model-reviewed may be complete; publication remains blocked pending actual qualified review |
| Offsets | Product §13 gives UTF-16 as example; Implementation §4 specifies UTF-16 API offsets | Canonical offsets must declare units; export UTF-16 code units and stable token IDs |

For 3,000 entries with exactly one taught sense each, the lower bound is **36,000 listening + 36,000 reading + 9,000 speaking + 9,000 writing + 3,000 introductions = 93,000 asset associations**, excluding reusable resources. The 72,000 receptive associations entail **216,000 question associations**. Polysemy can raise these totals. Supporting occurrences do not count. Unique authored items and assessed associations must be reported separately if an asset legitimately assesses multiple targets.

## Curriculum and integration requirements

- Keep lexical entry, sense, pronunciation, written form, usage pattern, and situation distinct. Stable IDs survive spelling fixes, frequency changes, and HSK remapping (Product §§4,13).
- Pin frequency source/version, corpus domain and period, tokenizer/normalization, rights, original measures/ranks, and mapping confidence. Frequency is corpus dependent, not a learner-knowledge guarantee (Product §4).
- Store HSK frameworks and editions separately, preserve grouped bands, permit not-listed/unresolved mappings, and distinguish proficiency standards from exam syllabi (Product §4).
- Include simplified forms and standard Mandarin/pinyin first, with explicit alternate-form and contextual-reading records. Do not claim complete traditional or regional coverage (Product §§1,11).
- Use an explicitly taught foundation and grammar allowance for early vocabulary. Record glossed exceptions. The 95% familiar non-target running-token target is provisional and learner-specific; inspect unknown types as well (Product §§4,10).
- Every asset declares primary assessed targets, secondary assessed targets, or supporting roles. Target senses and patterns need evidence links. Content families connect translations, adaptations, text/audio versions, and equivalent stories to prevent leakage (Product §10).
- Questions assess meaning, a substantive detail, and an implication/relationship when supported. At least one requires the target sense. English and Chinese versions assess the same fact; Chinese question difficulty must fit the learner (Product §6).
- Use objective formats initially, with keys and exact evidence spans. Do not treat Chinese answer grammar as an unintended writing test (Product §6).
- Published bundles need immutable versions, rights, generator/prompt/validator/reviewer versions, source lineage, known issues and withdrawal status, grammar/difficulty metadata, tokens, and listening delivery/pronunciation metadata (Product §10).
- Module-specific content must work independently. Approved content for disabled modules is not a selection prerequisite. All 15 nonempty combinations share the fixed order; empty selection pauses structured practice. No content may grant disabled-skill mastery (Product §§4–5,8).
- The app repository's observed root contains only a README; no implemented contracts were provided to this reviewer. The proposed content schema is therefore a candidate interchange format, not an already integrated app contract. Integration must map to future `packages/contracts` source definitions without modifying generated contracts by hand (Implementation §§3–4).

## Productive practice and reusable material

Guided opportunities must elicit meaningfully independent uses, with proactive prompts, avoidance redirection, correction, and fresh opportunities. A copied correction is assisted practice, repeated target tokens in one turn are not multiple successes, and unclear recognition is neutral. The current safeguards are eight assessable opportunities or about eight minutes; only application policy can enforce or change them (Product §7).

The writing rubric is exact: content 0 for off-task/uninterpretable/no required reason, 1 for partial or unclear/thin reasoning, 2 for appropriate coherent reasoning; usage 0 for absent/wrong sense, 1 for recoverable but awkward/correction-needed use, 2 for correct natural sense/construction/register at level. Unrelated grammar is feedback unless it affects these dimensions. First submissions remain immutable; reference copying cannot retroactively establish unassisted success (Product §7).

Additional reusable written resources should cover proactive free-conversation topics and follow-ups, correction-intensity guidance, brief feedback for absent target/wrong sense/unnatural usage/recognition uncertainty, writing rubric anchors, and supportive closing/pending/early-end guidance. Scope their exact quantities in the manifest. They must not duplicate application-owned scoring or termination logic.

## Validation and publication gates

Mechanical validation must cover sense links, source and HSK versions, families, target/support distinctions, tokens and UTF-16 conversion, question references and evidence, replacement availability, missing/withdrawn dependencies, and immutable release manifests (Implementation §8; Product §§10,13). Linguistic review separately checks naturalness, meaning, level, bilingual equivalence, answer validity, construction diversity, and whether the target meaning is actually tested.

Human review of the pilot is complete coverage, not sampled by default. A second model can find defects but does not supply human approval. Listening publication additionally requires actual audio with pronunciation/tone, speaker separation, clipping/silence, timing, and alignment checks. Written completion cannot imply audio readiness (Product §10).

Keep grading evaluation separate from production lessons and prompt-tuning examples. Product §15 requires a reviewed set with wrong-sense, avoided-target, assisted-copying, irrelevant-writing, regional, noisy-speech, and manipulation cases; at least two qualified Mandarin reviewers assess a subset and adjudicate disagreements. Provisional measured release gates are **at least 85% exact agreement per writing dimension** and **less than 5% false acceptance of target-use failures**, with sample sizes, uncertainty intervals and subgroup reporting. These are not results achieved by this content task.

Before learner-facing publication: complete the scope manifest and all repairs, resolve rights and unresolved lexical claims, secure qualified human editorial approval, produce and check listening audio, integrate approved immutable bundles with the app, and satisfy the separate product pilot/release gates. Ordinary learner recruitment must wait for G5; authoring alone does not establish G5 (Implementation §§4–5,12).

## Unresolved items for coordinator

1. Record whether this workstream uses the user's 3,000 fallback or an explicitly chosen exact pilot size; preserve the approximately-100 pilot evidence.
2. Pin actual source ranking, lexical sources, and exact HSK editions before freezing lexical batches.
3. Freeze exact sense/pattern inventory and reusable-resource quantities; totals above are lower bounds only.
4. The app has no implemented content contracts in the observed repository snapshot. Document integration as proposed/pending until those exist.
5. Qualified human reviewers, recorded review decisions, separate held-out material, and audio remain genuine release dependencies.

No teaching assets were authored by SPEC-001. Validation: companion JSON parsed successfully using Python's JSON parser.
