# PROD-0001 handoff

This batch contains **35 authored drafts** for the frozen LEX-0001 inventory in dataset `zh-Hans-en-3000-0.1.0`: five introductions, fifteen guided-speaking briefs and fifteen writing tasks. Each of the five senses has one introduction, three speaking briefs and three writing tasks. All eight usage patterns are associated with productive practice.

- `s000001` 我: volunteering and personal choices, requesting help as a recipient, and identifying possessions.
- `s000002` 你: asking a friend questions, giving a friend advice, and identifying the addressee’s possessions.
- `s000003` 今天, calendar day: current-day schedules, clothing, deliveries and choices.
- `s000004` 今天, present period: reflective multi-year contrasts involving learning, a fictional shop and a fictional neighborhood. These are explicitly separate from same-day events.
- `s000005` 明天: next-day preparation, rescheduling and explaining next-day tasks.

The source reference `cedict-20261103` supports lexical meanings. Scenarios, example sentences, expanded explanations and construction guidance are original editorial material; the dictionary does not endorse them. Construction claims remain pending qualified human review as specified in the lexical freeze.

## Files and checks

`build.py` packages fixed authored content, with no lexical substitution expansion. Rebuilding resets the file to author drafts; preserve coordinator annotations and later revisions separately before any rebuild.

```bash
python batches/productive-0001/build.py
python batches/productive-0001/validate_authorship.py
```

The local validator passed JSON parsing, 35 unique IDs, exact per-sense quantities, frozen entry/sense/pattern references, source IDs, required bilingual field presence, introduction pinyin/translations, three speaking opportunities, writing rubric labels, post-submission-only reference responses and honest draft/pending-human statuses. See `authorship-validation.json`.

## Remaining integration and review

- Coordinator must annotate static text and each learner-facing speaking/prompt field, resolve support vocabulary and offsets, and run the full schema/mechanical suite. The local check is deliberately narrower and does not assert full mechanical validation.
- `declared_support_glosses` provides author-selected scaffolds. The list is not an exhaustive token inventory. Grammar exception records identify several needs, but exhaustive grammar analysis remains open.
- The broad-present 今天 sense requires past-to-present discourse and more scaffolding than calendar-day 今天. Do not serve it as an equally easy replacement for the calendar sense.
- Check tone-mark pinyin, tone sandhi conventions, Mandarin naturalness, bilingual semantic parity and difficulty independently. No audio or measured duration is produced.
- Guided speaking briefs offer three distinct elicitation opportunities, but the application owns attempts, counters, maximum limits and termination. Directly repeated corrections cannot become independent success.
- Writing references are hidden before submission; alternative coherent responses remain acceptable. The two rubric axes are independent and application-owned.
- All 35 assets await independent model review and qualified Mandarin human approval. None is production-approved. No held-out evaluation examples are included.

## Revision 2 repair checkpoint

Independent review `reports/productive-review.json` prompted 27 revised records. The annotated revision-1 corpus is preserved at `revisions/assets-v1.jsonl`; changed records now have revision 2 and `lineage.supersedes = <id>@1`. `repair_v2.py` records the fixed edits, and `repair-v2.json` lists changed IDs. Do not run the initial `build.py` over integrated revisions.

The five adapted story clusters now share family IDs: the two book introductions, three-year learning journey, five-year shop, old/new street photographs, and postponed next-day meeting. Missing required reasons are explicitly content 0. Tomorrow wording, frozen present-period pattern boundaries, fictional setup language and all writing expectations were repaired. Observed missing grammar constructions have explicit exception records pending canonical review.

`a-000003-writing-006` has a changed canonical/reference text and requires token reannotation. Speaking payload wording also changed and needs field-relative annotation. The coordinator owns those annotation repairs and the 有时间 segmentation repair. Annotation review, exact grammar binding and human review remain open. Repaired content remains draft with model recheck pending, not self-approved.
