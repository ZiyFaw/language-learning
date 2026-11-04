# LISTEN-0001 handoff

48 original listening scripts, 144 comprehension questions with English/Chinese prompts/options/explanations and exact unique evidence quotes. Entry quotas: 我 12, 你 12, 今天 12 (calendar 6; present-period 6), 明天 12. All eight assigned patterns are associated. Families are unique across this batch; no reading story was reused. Cross-batch semantic-family review remains required.

Source-backed frozen inputs: LEX-0001; CC-CEDICT cedict-20261103 SHA256 2ec9a065cee371c2ee6a75adda056deef979ee336a7ae45b3d25f2ef2e6d427f. wordfreq-3.1.1 large zh SHA256 e079d7aaff1cfb92874850cb3ffbc7b611af939d9d671c1cbda932d968467cdd. Sources support lexical objectives, not the newly authored fictional scripts. No claim of source endorsement.

Run `python batches/listening-0001/build.py` to reproduce the authored unannotated draft and author-checks.json. **Do not run this over a later annotated/reviewed revision without preserving its lineage.** The serialization code packages fixed individual content; it does not produce story variants through word substitution.

Author checks passed: JSON serialization/parsing, 48 assets, 144 questions, three per script, target-dependent flag in every asset, unique exact evidence quotations, all assigned patterns, all per-entry/per-sense quotas. Estimated speaking durations are 15.33–22.00 seconds at 180 Han characters/minute, without extra pauses. No audio produced or measured. Actual speech timing, contextual pronunciation and listening suitability remain unverified.

Coordinator must add token annotations/evidence UTF-16 spans, support entries and difficulty metadata; then run `python tools/validate.py --batch batches/listening-0001`. These annotations are not complete at this author handoff. No structural, independent model, human or publication pass is asserted by author checks.

Review concerns:

- Early-entry scripts necessarily exceed rank ceilings. Scaffolds and actual learner-knowledge checks are required. `author_scaffold_candidates` is partial, not exhaustive; `grammar_exceptions` is a declared provisional list. Token and phrase segmentation needs review.
- Keep fictional personal names intact as name labels; do not claim their component characters are known vocabulary. The neutral scenario legend identifies the first and replying voices so pronoun questions do not depend on guessing an unnamed voice. The audio renderer must present that legend.
- Present-period 今天 scripts are short progress-recap monologues. Their rhetorical register and vocabulary need a higher scaffolded profile than literal-day scripts; do not serve them as equally easy merely because the entry is frequent.
- The next-day questions require relating today’s constraints to tomorrow’s plan. Their evidence span may be the full short dialogue where the necessary facts occur in both turns.
- Some grammar constructions (把, complements, 先/再, conditions, temporal clauses) exceed the initial foundation. Listed grammar exceptions require teaching/glossing and editorial confirmation.
- Bilingual semantic parity, naturally spoken Mandarin, target sensitivity of pronoun questions, plausible distractors, and semantic family diversity still require independent review. All statuses remain draft/pending. No qualified human has approved this batch.

## Revision 2 after independent model review

All 48 records now revision 2 because answer options were independently shuffled per question with a recorded SHA-256 seed. Previous records are preserved in `history/assets.v1.jsonl`; each new record links `lineage.supersedes` to its prior `id@1`. `repair_v2.py` is the deterministic v1-to-v2 transform; the earlier build.py creates v1 only and must not replace v2.

All twelve 你 scripts were rewritten with contrasting speaker/addressee/third-person roles, ownership or action consequences. The target utterance alternates between first and replying speakers; target questions occupy different positions and no longer always ask who the second speaker is. Responses do not simply restate the correct owner with 我的. Broad-period 今天 007/008 now ask about sustained changes and new capabilities, with 008's metalinguistic day paraphrase removed. The lender/borrower ambiguity in 我 009's Chinese question is corrected.

Manual `payload.named_entities` lists enumerate fictional personal names; no name extractor is inferred from arbitrary 小-prefixed words. Estimated durations are now 15.33–25.00 seconds; all remain estimates without audio. Independent re-review and coordinator annotation remain required. Revision 2 must be frozen before any later tool adds evidence offsets and vocabulary metadata.

## Focused revision 3

Independent re-review found that three revision2 target questions still exposed an answer through water temperature, charging status, or book/drawing cues. Assets `a-000002-listening-002`, `a-000002-listening-008`, and `a-000002-listening-012` now ask directly about ownership or assigned use, requiring the contrast between 你/你的 and 我/我的. Only those three records are revision3; the other45 retain their current versions. Existing transcript/token text is preserved. Short exact target evidence spans are recalculated in UTF-16. Prior versions of these three records are preserved in `history/assets.repaired-three.v2.jsonl`; their new lineage points to `id@2`. `repair_v3.py` is idempotently guarded against applying twice. Re-review remains pending at handoff.
