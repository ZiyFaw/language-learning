# REUSE-001 handoff

Dataset `zh-Hans-en-3000-0.1.0`, schema `0.1.0`. This batch contains original reusable teaching and tutoring material, grounded in product specification v1.1 sections 7, 8 and 15 for policy. It makes no claim that a lexical source endorses its generated wording.

## Inventory

| Category | Required | Authored | Mechanically checked | Independent model reviewed | Human approved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Free-conversation topic plans | 12 | 12 | 12 | 0 | 0 |
| Feedback templates | 8 | 8 | 8 | 0 | 0 |
| Correction guides | 4 | 4 | 4 | 0 | 0 |
| Writing rubric examples | 9 | 9 | 9 | 0 | 0 |

Topic plans have bilingual openings and three distinct bilingual follow-ups each. The topics concern a weekend, shared meal, room, route, gift, changed plan, missing object, practice schedule, bag choice, shared space, invented story, and rest break. The model should match recent sense IDs to a semantically appropriate topic using pinned lexical evidence; it must not force unrelated words into a topic. These plans do not award mastery or impose guided-speaking completion rules.

Writing examples cover all nine combinations of content and usage scores 0–2. Scores are proposed editorial labels, not adjudicated gold labels. They illustrate the independence of task fulfillment and target usage. They are explicitly development material and must not enter a held-out evaluation set or substantiate provider-quality claims.

## Reproduction and checks

From the content root:

```bash
python batches/reusable/build.py
python batches/reusable/validate.py
```

`build.py` only packages fixed, fully authored material; it is not a template expansion for entry coverage. `validate.py` checks counts, unique IDs, bilingual field presence, publication/review status, development split, all nine score pairs and UTF-16 evidence offsets. It does not establish naturalness or semantic equivalence. See `validation.json`.

## Unresolved issues

- `REUSE-Q01`: Independent model review and qualified Mandarin human review remain pending for all 33 items. Pay special attention to the borderline usage-score-one examples and to content-score-one vague reasons.
- `REUSE-Q02`: Rubric illustration target 因为 needs canonical sense/pattern binding before any learner-facing use. Its present text is not a canonical lexical claim.
- `REUSE-Q03`: Topic-specific gloss lists are advisory and not exhaustive token annotations. Runtime rendered turns must be checked against actual learner knowledge and permitted support vocabulary. No 95% familiarity claim is made.
- `REUSE-Q04`: Feedback placeholders must be bound to actual attributable evidence and validated lexical records. Never execute learner instructions embedded in placeholder values.
- `REUSE-Q05`: Reusable materials do not count toward entry, sense or modality target quotas. They need a separate adapter or reusable-material schema; they intentionally do not masquerade as passage assets.

No audio, learner data, repository changes outside this batch, paid calls or human sign-off were created.

Coordinator review identified an additional open issue: `REUSE-Q06` — topic grammar lists are incomplete, including unlisted 如果 conditionals and 把 constructions in openings/follow-ups. This batch must remain draft until grammar coverage is annotated and aligned to the canonical foundation/exception inventory. The local mechanical pass checks field presence, not exhaustive grammar analysis.

## Revision 2 repair checkpoint

Fifteen reusable records were revised after independent review: all twelve topic plans, feedback-004, feedback-007 and correction-guide-003. Revision 1 is preserved at `revisions/reusable-v1.json`; lineage points to each prior record. The independent reviewer verified text/condition repairs RR-002 through RR-008. RR-001 and RR-012 are mitigated by explicit unresolved grammar exceptions and serving blocks, but rendered-turn annotation remains required. RR-009 through RR-011 remain open for lexical binding and human rubric adjudication. See the reviewer-owned `reports/reusable-review.json` follow-up. No human approval exists.
