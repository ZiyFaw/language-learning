# Independent reusable-content model review

All 33 records reviewed: 12 topic plans, 8 feedback templates, 4 correction guides, and 9 rubric examples. Decision: **changes required**. This is model review, not qualified human editorial approval.

Reviewed file SHA-256: `408fb8942dad019e11958cc210ba2c354bb06aab23a14973874df3b2d23c421d`. Per-record hashes and complete findings are in `reusable-review.json`.

The rubric response-only projection was considered before the current key read, but inherited context already contained keys; this was not a blinded solve. All nine proposed score pairs are plausible, with explicit adjudication concerns for examples 002, 004, 005, and 006. UTF-16 evidence spans passed. No held-out evaluation or provider accuracy claim was made.

## RR-001 — major

Records: free-topic-001, free-topic-002, free-topic-003, free-topic-004, free-topic-005, free-topic-006, free-topic-007, free-topic-008, free-topic-009, free-topic-010, free-topic-011, free-topic-012.

Lists omit grammar actually used by Chinese prompts: 如果 conditionals in 001–006, 008–010 and 012; 把 in 003 and 008; 着 in 004 and 011; causative 让 in 010; result complement 到 in 007. The current foundation registry does not cover these constructions. A list of basic prerequisites is therefore insufficient for suitability checking.

Repair: Add reviewed grammar IDs and explicit scaffolded exceptions to each affected topic, or simplify the prompts. Mark these plans unavailable to a learner until rendered-turn prerequisite checks pass. Do not imply beginner suitability solely from the current lists.

## RR-002 — moderate

Records: free-topic-001, free-topic-002, free-topic-003, free-topic-004, free-topic-005, free-topic-006, free-topic-007, free-topic-008, free-topic-009, free-topic-010, free-topic-011, free-topic-012.

你可以想一个情况 is understandable but unnatural as a repeated learner instruction.

Repair: Use 你可以想象一个情境 or 你可以编一个小故事, adapting the English to the chosen meaning; gloss 想象/情境 if required. Preserve learner freedom and topic-switch rule.

## RR-003 — moderate

Records: free-topic-001.

Who could join you is translated as 谁可以一起去, which assumes going out even though the prior choice explicitly includes staying home.

Repair: Use 谁可以和你一起做这件事？他们可能喜欢什么？ or branch the follow-up according to the learner choice.

## RR-004 — moderate

Records: free-topic-008.

我们想一个学习的人。他有十分钟练习 is stilted Mandarin and underspecifies what practice means relative to the English learner scenario.

Repair: Use 想象一下，有个人要练习中文，但只有十分钟。他可以做什么？ Add 想象 and 但 to declared supports as needed.

## RR-005 — minor

Records: free-topic-002, free-topic-003, free-topic-006.

选一顿饭, 更多空的地方, and 建议什么别的时间 are understandable but less natural for these contexts.

Repair: Consider 给两个朋友安排一顿饭, 更多活动空间, and 你想换到什么时间？; update matching English wording and support metadata.

## RR-006 — moderate

Records: feedback-004.

The template says You explained your idea / 你说明了自己的想法, but the only rendering condition is valid opportunity with target absent. A target-absent response may contain no interpretable idea.

Repair: Require an interpretable relevant response before this template, or remove the unsupported positive assertion and say For this guided task, try using… / 这次引导练习中，请… .

## RR-007 — moderate

Records: feedback-007.

The template asserts Your choice is clear, yet the rule only requires a reason-demanding writing task. It could be applied to a response with no choice.

Repair: Require that a clear task-relevant choice is evidenced; otherwise use a neutral request to state a choice and reason.

## RR-008 — moderate

Records: correction-guide-003.

Guide steps include uncertain writing interpretation, but its only learner-facing message asks the learner to say the words again because they were not heard.

Repair: Supply separate speech and writing messages; writing version should ask for clarification of meaning without inventing an audio issue.

## RR-009 — major

Records: rubric-example-001, rubric-example-002, rubric-example-003, rubric-example-004, rubric-example-005, rubric-example-006, rubric-example-007, rubric-example-008, rubric-example-009.

Canonical 因为 sense binding and lexical evidence remain explicitly unresolved. This is honestly labeled, but bars learner-facing publication and prevents treating these as source-backed assessment references.

Repair: Bind to the approved 因为 sense and pattern after lexical research, retain development-only split, and obtain human score adjudication. Do not infer the sense ID or claim held-out evaluation.

## RR-010 — moderate

Records: rubric-example-002, rubric-example-005.

Usage=1 is plausible, but the dangling 的 errors could be interpreted as surrounding-clause errors rather than misuse of 因为. The product rubric says unrelated grammar must not silently become a third scoring dimension.

Repair: Human adjudication should explicitly decide whether the entire causal clause is the assessed construction; otherwise replace with a clearer target-construction error such as the misplaced 的 immediately after 因为 used in example-008. Do not tune a grader on an unresolved boundary.

## RR-011 — moderate

Records: rubric-example-004, rubric-example-005, rubric-example-006.

Content=1 is plausible for a thin reason, but 比较好 is near the boundary between a thin reason and no required reason (content=0). Current explanations emphasize that it does not explain the preference, leaving the boundary underspecified.

Repair: State the thin-reason versus no-reason adjudication rule and have human reviewers resolve it before calibration. Keep scores proposed, not gold labels.

## RR-012 — moderate

Records: free-topic-001, free-topic-002, free-topic-003, free-topic-004, free-topic-005, free-topic-006, free-topic-007, free-topic-008, free-topic-009, free-topic-010, free-topic-011, free-topic-012.

Potential gloss lists are expressly advisory and lack exact token annotations or complete grammar exceptions; current records are plans, not fully annotated ready-to-serve learner turns.

Repair: Retain advisory status, require annotation/lexical resolution and difficulty checks on every rendered turn, and do not count these plans as static sense-specific target assets.

Application authority and free-conversation policy are preserved throughout. Fix grammar/difficulty declarations, phrasing and conditional feedback before serving; bind rubric lexical targets and obtain human adjudication. No source files were edited by this review.

## Revision-2 recheck

Independently checked all 15 revised records against SHA-256 `dcfa31fbc8000bd166693921664068f52d86a4d2c21374f11f9d56633e582a8b`. Text/condition repairs RR-002 through RR-008 are verified. RR-001 and RR-012 are mitigated by explicit unresolved grammar exceptions and serving blocks, but canonical bindings and actual runtime annotation checks remain unfinished. RR-009 through RR-011 remain open for lexical binding and rubric adjudication. The original revision-1 findings above remain historical evidence. No human approval or learner-facing publication approval is granted.
