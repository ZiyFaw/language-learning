# Productive-batch independent model review

Reviewed all **35 assets**: 5 introductions, 15 guided-speaking briefs, and 15 writing tasks. Decision: **changes required**. Human review remains pending.

The reviewer authored the frozen lexical batch but did not author these exercises. This is independent exercise review, not independent lexical adjudication. Source file SHA-256: `d75364a149aa7c3c57fb6a6ba81d63e4c367ad84676fcc017b3e81bea36a6b8b`. Per-record hashes/revisions are in `productive-review.json`.

Core meanings and introduction pinyin are generally sound; all speaking briefs have three distinct opportunities, and all writing tasks require reasoning with hidden, nonexclusive reference wording. App counting/termination and separate scoring axes remain intact.

## PR-001 — major

Assets: a-000004-writing-002, a-000004-writing-003.

有时间 is incorrectly segmented as 有时 + 间. 有时 means sometimes, while these references require possession/availability 有 + 时间. Correct offsets alone do not establish lexical correctness.

Repair: Override segmentation to 有 + 时间 in the exact contexts, regenerate token IDs/offsets/support lists with version lineage, and review all similar matches across the batch. Do not use sometimes as a learner prerequisite for having time.

## PR-002 — major

Assets: a-000001-speaking-001, a-000001-speaking-002, a-000001-speaking-003, a-000002-speaking-001, a-000002-speaking-002, a-000002-speaking-003, a-000003-speaking-001, a-000003-speaking-002, a-000003-speaking-003, a-000003-speaking-004, a-000003-speaking-005, a-000003-speaking-006, a-000004-speaking-001, a-000004-speaking-002, a-000004-speaking-003.

All 15 speaking records have empty canonical text and empty token/support arrays, while their openings/opportunities/instructions contain Chinese. The approved_support_forms lists are partial word lists and do not provide complete lexical annotation or field-relative offsets.

Repair: Annotate every learner-facing Chinese payload field with immutable field paths, UTF-16 spans, lexical candidates, required-known vocabulary and exceptions; validate live tutor turns separately. Preserve empty canonical text if schema requires, but do not count it as complete speaking annotation.

## PR-003 — major

Assets: a-000001-introduction-001, a-000002-introduction-001, a-000003-introduction-002, a-000003-speaking-004, a-000003-writing-004, a-000003-speaking-005, a-000003-writing-005, a-000003-speaking-006, a-000003-writing-006, a-000004-speaking-002, a-000004-writing-002.

Closely adapted contexts are assigned distinct families: two book-to-take-home introductions; the same three-year Chinese-learning journey; the same five-year shop initially with one table; old/new street photos and garden; moving a meeting to tomorrow because today involves work. In particular the learning-journey introduction substantially supplies the later writing reference.

Repair: Assign shared underlying family IDs within these clusters (or document explicit family relationships), then prevent prior exposure from being counted as fresh assessment evidence. If separate unseen practice is needed, author a materially different context. Keep asset IDs and modality roles distinct.

## PR-004 — major

Assets: a-000004-writing-002.

A new time without a reason is described as only partly addressing the task, but the shared rubric explicitly assigns content 0 when the required reason is absent. This can induce inconsistent content scoring.

Repair: State explicitly: a proposal with no required reason receives content 0; a supplied but thin/unclear reason may receive 1. Keep usage scored separately.

## PR-005 — moderate

Assets: a-000001-introduction-001, a-000002-introduction-001, a-000003-introduction-002, a-000001-speaking-001, a-000001-speaking-003, a-000002-speaking-001, a-000002-speaking-003, a-000003-speaking-004, a-000004-writing-001.

Some actual constructions are neither prerequisites nor explicit exceptions: 带回 direction/result in the two book introductions; 能 and 用+language/manner in broad 今天 introduction; 准备好 in meal speaking; 着 in belongings speaking; 还是 alternative questions in friend-preference speaking; 要…了 imminent event in packing; duration 三年了 and 把 in broad-period instructions; 为+purpose and 所以 in tomorrow preparation. Several appear in foundation vocabulary, but vocabulary allowance does not establish grammar coverage.

Repair: Add reviewed grammar dependencies or narrow explicit exception records, including the prompt fields. For common foundation vocabulary such as 所以, decide and document whether its construction is taught in the existing g-reason-yinwei allowance; do not silently equate words with construction knowledge.

## PR-006 — moderate

Assets: a-000004-speaking-001, a-000004-speaking-002.

我们想下一天去看朋友 is stilted where the fictional speaker means tomorrow; 说明天你什么时候有时间 is awkward and initially parses as 说明.

Repair: Use 我们想明天去看朋友 and 说说明天你什么时候有时间 (or 请说明你明天什么时候有空). Keep reference-day explanation outside the natural dialogue.

## PR-007 — moderate

Assets: a-000003-speaking-005.

走到今天 introduces an achievement/path-to-the-present construction beyond the frozen p000007 present-period contrast. The learner prompt supplies the exact phrase that is also offered as an acceptable pattern; this may prime an assisted reproduction and the construction boundary is not recorded.

Repair: Either keep the existing objective with a fresh unsupplied long-term contrast prompt, or ask the coordinator to add/review the 走到今天 construction and record when supplied wording makes a response assisted. Do not silently expand a frozen usage pattern.

## PR-008 — moderate

Assets: a-000003-speaking-006, a-000003-writing-006.

今天的+place/life and 今天的样子 are attributive present-period patterns, while p000007 is frozen as a present-period clause contrast. Sense is appropriate, but construction coverage claims need an explicit extension.

Repair: Record the attributive pattern as a reviewed subpattern or separate stable usage-pattern ID; otherwise restrict these assets to the approved contrast construction. Preserve the correct present-period sense.

## PR-009 — moderate

Assets: a-000003-writing-005, a-000003-writing-006, a-000004-writing-002, a-000004-writing-003.

All annotations are automatic_unreviewed. Beyond the concrete 有时间 error, compound/complement boundaries such as 坐下+来 need contextual judgment and support senses are not resolved. A successful mechanical check is not an annotation approval.

Repair: Run a contextual annotation review over the entire authored text and all payload fields; retain alternatives where appropriate. Attach per-token review evidence rather than promoting all records merely because offsets pass.

## PR-010 — minor

Assets: a-000003-writing-001.

在一个想象的情况里 is comprehensible but less natural than the fictional setup used elsewhere.

Repair: Use 假设今天下雨 or 想象一下，今天下雨 with an appropriate glossary for 假设/想象. Keep the English scenario equivalent.

## PR-011 — moderate

Assets: a-000001-writing-001, a-000001-writing-002, a-000001-writing-003, a-000002-writing-001, a-000002-writing-002, a-000002-writing-003, a-000003-writing-001, a-000003-writing-002, a-000003-writing-003, a-000003-writing-004, a-000003-writing-005, a-000003-writing-006, a-000004-writing-001, a-000004-writing-002, a-000004-writing-003.

A shared expectations string asks for the requested choice or comparison even in request, ownership explanation and invitation tasks that require neither a choice nor a comparison. This can distract learners from the actual communicative goal.

Repair: Write type-specific expectations: a request and reason, ownership guess and evidence, invitation and explanation, comparison and significance, or choice and reason. Preserve one-to-three short-sentence guidance where suitable.

The major integration defects are contextual segmentation, missing annotations for speaking payloads, unlinked adapted content families, and the missing-reason scoring inconsistency. Fixes require new immutable revisions and affected checks. This report does not approve any asset for learners.

## Final annotated revision recheck

Source SHA-256: `754c76e4ac80ad57172864032e0835863d204893921f664e134509d74725b95f`. Checked the 27 authored revision-2 repairs, the residual revision-3 speaking prompt, all five family clusters, all 15 writing expectation/rubric conditions, and six corrected segmentation contexts. Checked 180 Chinese field annotations and 2769 UTF-16 token spans against current text; no mismatches. Original full review above remains historical evidence.

Verified repairs close PR-001, PR-002, PR-003, PR-004, PR-006, PR-007, PR-008, PR-010 and PR-011. PR-002 closes missing annotation structure, not semantic annotation review. PR-005 grammar bindings and PR-009 contextual dictionary/sense decisions remain pending. The new field annotations correctly separate 不/明白, 要/不/要, 做/不/完/了, 明天/见面/前 and 有/时间 in the reviewed contexts.

All current records are hashed individually in the JSON report. Mechanical validity and this targeted model recheck do not approve the drafts for learners. Qualified human review, context-specific support-sense choices, grammar/scaffold decisions and runtime family exclusion remain required.

## Supplemental writing asset review

Reviewed `a-000003-writing-007@2` only, raising the cumulative productive review count to **36**. Per-record canonical SHA-256: `a85a851fbfa5ddedd07168c25a90cbee637a16e0787132113d055d1093c74131`. The repair-group scenario is distinct from the earlier learning/shop/street families. Its three-year contrast and weekly rotation support present-period 今天; the task requires a work arrangement and reason, preserves two scoring dimensions, hides the nonexclusive reference response, and now explicitly says four members can repair in both languages.

The minor bilingual clarification is verified. 3 Chinese field annotations and 154 field-token spans match exact text. Grammar bindings, actual learner scaffolding and contextual lexical decisions remain pending; specifically retain review of the classifier/人 alternative to the automatic 个人 token in 四个人. This model-reviewed draft is not human-approved or publication-approved. No full reread of the prior 35 assets was performed for this supplement.
