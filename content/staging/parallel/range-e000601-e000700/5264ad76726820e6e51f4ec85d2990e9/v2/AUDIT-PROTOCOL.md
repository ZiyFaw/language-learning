# Run-local instructions for independent starter auditors

Use the exact bounded `audits/JOB/packet.json` assigned by the coordinator. Repository: `/workspace/language-learning`. No workers, commits, branch changes, shared edits, content edits, or changes to previous immutable files. Requested route gpt-6.1-sol/high; actual_model null when unavailable. This is a starter sample audit, never full-bank, human, audio or renderer approval.

## Blind phase

Read only this protocol, assigned packet.json and its listed blind inputs. Do not inspect full bundles, semantic files, author/repair handoffs, old reviews, keys, explanations or evidence before answers are saved. Solve independently. Import `starter` from `/workspace/language-learning/content/production/starter` only for deterministic read/digest/save helpers. Save `ENTRY-answers.json` beside the input with `reviewer_identity` equal to packet reviewer_identity, `blind_sha256 = starter.digest(parsed ENTRY-blind.json)` (not the dispatch packet), `recorded_at` actual UTC, and `answers: [{asset_id, question_id, answer}]`. Notify coordinator and await reveal. Never generate reveal yourself.

## Reveal phase, only after coordinator confirms

Read coordinator-created `ENTRY-reveal.json` and any exact flags/previous repair findings explicitly supplied after blind answers. Inspect all five records, the objective, main-text and Chinese-field contextual annotations. Check naturalness, bilingual equivalence, selected meaning/reading, unique defensible key/evidence/distractors and whether understanding target meaning is needed. Avoid a universal optional-word deletion test. Exact-target answer copying is a concrete shortcut. Check intro leakage, self-contained modules, four materially distinct situations (listening/reading intentionally share family), hidden productive examples and corrections, required writing reason and separate content/target-use scores. Same lexical action across different stories is not itself family reuse. Preserve actual blockers and minor issues without inventing extra completion requirements.

Save `ENTRY-report.json` beside reveal, with:
- scope: starter_sample
- reviewer_identity: exact packet identity
- requested_model: gpt-6.1-sol; actual_model: null if unknown; reasoning_effort: high
- reviewed_at: actual UTC
- reveal_sha256: starter.digest(parsed reveal)
- bindings: exact reveal.bindings
- flags_sha256: exact coordinator-supplied digest (starter.digest([]) when no flags)
- decisions: exactly five `{asset_id, decision: pass or blocking, blocking_findings: [] or precise findings}` objects; optional per-decision minor_findings and notes
- resolved_flag_ids: only supplied flag IDs actually decided, with explicit disposition of each

Use precise field, evidence and proposed action for findings. A repair recheck binds the NEW revision/hashes and explicitly checks old concerns without erasing old reports. Keep these reports immutable. Tell coordinator paths and outcome; do not append audits to current bundles yourself.

Format check before handoff: `resolved_flag_ids` must be a list of ID strings, never objects. Put detailed dispositions in a separate `flag_dispositions` field. For an all-pass report, after reveal you may read the current bundle and use `starter.audit_pass(bundle, {blind, answers, reveal, report})` in memory to check serialization/bindings. Genuine blocking reports should remain blocking; never change a linguistic decision merely to make this check true. Preserve an incorrect saved report and issue a separately named format correction instead of overwriting it.
