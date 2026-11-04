# READ-0001 handoff

48 authored reading drafts, 144 bilingual multiple-choice questions. Entries e000001/e000002/e000003/e000004 each have 12 passages. Senses s000001/s000002/s000005 each have 12; calendar 今天 s000003 and present-period 今天 s000004 each have six. All eight assigned patterns appear. All families are distinct from one another and from listening, with no planned cross-modal story adaptation.

`build.py` packages fixed individually authored passages and question choices; it does not generate passages by replacing vocabulary or names. Re-running overwrites `assets.jsonl`, so do not rerun it after coordinator annotations without re-annotating. Question correct-option positions use a stable hash, not a predictable same-position rule.

Checks executed: `python batches/reading-0001/build.py`, JSON parse, 48/144 quantities, target-form presence, exactly three questions per passage, at least one declared target-dependent question, and each evidence quote occurs exactly once. Han character counts range 59–87, within the assigned 50–110 range. Detailed counts/checksum: `author-validation.json`.

Coordinator must add canonical tokens, actual support IDs, UTF-16 spans and difficulty data before running `tools/validate.py --batch batches/reading-0001`. Lexical annotation is not self-certified by this batch. Proper names (小林 etc.) require person-name segmentation/gloss handling; splitting them into ordinary dictionary senses would be misleading. `author_support_glosses` is an initial editorial scaffold list, not exhaustive vocabulary analysis. All assets remain draft, and all review/validation status fields remain pending.

Known review needs:

- Quoted 我/你 requires discourse-reference comprehension; reviewer should ensure every target question genuinely assesses that reference and cannot be solved from irrelevant details.
- Present-period 今天 passages intentionally use fictional histories and several-year contrasts. They need more discourse support than the calendar-day passages; do not serve them merely because the learner knows the characters 今天.
- Additional constructions occur beyond the narrow foundation, including quotation, serial actions, result complements, 比, 把, relative clauses, 一边…一边…, 先…再…, 才 and 过. These are explicit unresolved grammar-scaffolding requirements, not claimed mastered prerequisites. Review and register exact prerequisites/exceptions before publication.
- Compound segmentation, names, register, question difficulty and English/Chinese equivalence need independent model and qualified human review. Proper nouns are fictional, and no external factual claims are intended.
- `a-000004-reading-007` deliberately tests the reference time of a message read on the following day; it is more demanding than a simple next-day plan and should be tagged accordingly.
- No audio generated; no mastery/scoring rules changed; no held-out evaluation items created.

Source linkage supports intended lexical usages only. CC-CEDICT does not contain or endorse these original teaching stories. No author self-approval is claimed.

## Revision 2 repair freeze

Independent review `reports/reading-review.json` prompted revision 2. Preserved all revision-1 records in `revisions/assets-v1.jsonl`; all current IDs remain stable, with `lineage.supersedes` pointing to `id@1`. Reproduce the revision from its immutable baseline using `python batches/reading-0001/repair.py`; do not rerun `build.py` over revised records.

Specific repairs: cooking/eating parity; short-letter wording instead of 短信; removed explicit weekday answer restatements and revised delayed-message interpretation; improved implausible/type-mismatched distractors; natural English time phrases; removed unused support glosses. Scenario display labels for the two repaired temporal items were made non-answer-revealing; IDs and underlying contexts remain unchanged. Per-asset actual fictional names are listed in `payload.named_entities`; no person entity is inferred from 小东 inside 小东西. Declared grammar exceptions identify observed constructions but are editorial proposals awaiting human validation.

Related contexts are recorded for the shop-history reading/writing pair and umbrella reading/listening pair. Coordinator must enforce their selection exclusion or shared-family relation before using them as unseen evidence. Six broad-present 今天 readings explicitly remain scaffolded instructional comprehension, with unvalidated transfer suitability; additional transfer assessments are still needed for robust coverage review.

`repair-validation.json` records passing author structural checks, 48 assets / 144 questions, unchanged sense quotas, and exact evidence/name surfaces. Canonical tokens, support metadata and UTF-16 evidence spans were cleared for coordinator reannotation after this freeze. All statuses remain draft/pending; repair is not independent approval.
