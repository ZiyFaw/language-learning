# Product acceptance checklist

Original acceptance wording from product v1.1 §18. E01–E07 refer to [the board evidence ledger](board.md). “Verified” is limited to the stated environment and fixture; live Mandarin, native, device and operational gates remain explicit.

| ID | Requirement | Acceptance | Implementation / evidence | State |
|---|---|---|---|---|
| A01 | Frequency progression | Eligible new entries follow the pinned ordering; a manually added rare word does not move the frequency frontier | tests/learning/test_planning_progress.py; mixed-version/frequency and collection priority cases | Verified E01 |
| A02 | HSK mapping | One entry can carry separate editions and explicit unmapped status without changing its identity | tests/content/test_content.py::test_catalog_rank_and_script_changes_preserve_identity_and_hsk_edition | Verified E01 (structural mapping) |
| A03 | Multiple meanings | Failing one sense does not erase another sense’s evidence or mark every meaning mastered | tests/learning/test_planning_progress.py::test_selected_and_all_four_mastery_common_senses | Verified E01 |
| A04 | Introduction | Viewing the card creates exposure but no successful review | tests/backend/test_product_coverage.py::test_introduction_is_independent_and_exposure_is_not_assessment | Verified E01 |
| A05 | Listening | Three valid clips and nine answers are required for default module completion | test_receptive_three_items_nine_answers + real-PG all-scope journey; native tone journey pending | Server verified E01; E05 pending; Mandarin review B04 |
| A06 | Reading | Questions depend on passage meaning, including the target sense | content validation requires target evidence; demo questions unreviewed | Structure verified E01; meaning quality B04 |
| A07 | Flag cancellation | Cancel before assistance opens preserves the current item | test_flag_cancel_confirm_and_committed_failure_preserved; native cancel test implemented | Domain E01; native E05 pending |
| A08 | Flag confirmation | Reveal is durable; leaving with zero selections still replaces the item | test_assisted_item_replacement_and_limit; real-PG assistance cases | Server E01; native E05 pending |
| A09 | Submitted results | Flagging after feedback cannot erase previously committed scores | test_postsubmit_assistance_keeps_original_failure_and_extra_practice | Verified E01 |
| A10 | Replacement exhaustion | No available replacement leaves a pending activity, never a fabricated pass | test_replacements_exclude_every_seen_family_and_stop_at_limit | Verified E01 |
| A11 | Chinese selection | Ambiguous segmentation and multiword spans can be corrected and saved without corrupt offsets | Unicode UTF16 tests in content/AI + native DomainTests; accessible span controls | Python E01/native span units E05 passed; integrated UI/device pending |
| A12 | Queue deduplication | Repeated selection does not create duplicate learning entries | tests/backend/test_product_coverage.py conversation-collection dedup + content queue tests | Verified E01 |
| A13 | Speaking success | Three independent correct uses trigger exactly one closing transition | AI and learning test_three_distinct_successes_close_once_and_duplicate_idempotent | Verified E01 with deterministic provider |
| A14 | Speaking correction | A corrected opportunity remains failed; repeating the supplied answer does not increment success | test_copying_supplied_correction_cannot_succeed; learning correction ledger | Verified E01 with controlled evidence |
| A15 | Speaking early exit | Two successes followed by ending cannot produce 100% or goal completion | test_speaking_vectors; failure/early-exit cases; native early-end journey implemented | Server E01; native E05 pending |
| A16 | Technical interruption | A crash, network loss, or uncertain recognition cannot create a learner failure | test_provider_failure_is_pause_not_failure; uncertain audio and pause-duration tests | Server E01; physical interruptions B05 |
| A17 | Writing rubric | Scores are restricted to two dimensions and three values; feedback evidence matches the submission | WritingEvidence schema, live HTTP contract double, evidence-span tests | Contract E01; actual grading B03/B04 |
| A18 | Score boundaries | Below 50, exactly 50, exactly 70, above 70, and exact 100 each enter the specified branch | test_exact_thresholds; exact scope arithmetic | Verified E01 |
| A19 | Precision | A displayed rounded 100 does not qualify as exact mastery | test_bounded_fraction_and_no_rounded_mastery; native display test implemented | Server E01; native E05 pending |
| A20 | Partial work | A missing required module blocks the scoped score; a disabled module outside the cycle snapshot does not | test_required_pending_but_disabled_ignored; real-PG all16 scopes | Verified E01 |
| A21 | Maintenance | Passive supporting exposure does not advance assessed mastery | test_exposure_served_consumed_assessed_distinct; test_uncertainty_assistance_and_passive_exposure_have_no_rating | Verified E01 |
| A22 | Relearning | Explicitly unknown mastered vocabulary reopens the affected learning objective | test_unknown_reopens_without_inventing_review_or_lapse | Verified E01 |
| A23 | Free practice | Casual conversation does not automatically grant formal mastery | test_safeguards_and_free_mode; collection does not score | Verified E01 |
| A24 | Retry safety | Duplicate API calls, turns, and worker jobs produce one canonical learning effect | real-PG concurrent retry, job lease, idempotency payload and unique effect tests | Verified E01 |
| A25 | Offline sync | Work survives restart and reconnect; conflicting devices cannot double-count a review | real-PG sync conflict/replay; native LocalStore restart/outbox tests implemented | Server E01; native E05 pending |
| A26 | Content revisions | Historical attempts retain the correct text, answer key, and rubric version | Immutable content snapshots, localized attempt and audio new-version tests | Verified E01 structural behavior |
| A27 | Model regression | Provider or prompt changes pass held-out evaluation before deployment | evals/harness rejects mock or missing-review release claims | Harness E01; held-out live report B03/B04 |
| A28 | Privacy | Export and deletion reach all retained data locations; logs omit raw submissions | tests/backend/test_security_recovery.py; versioned media contract; redacted telemetry tests | Local E01; actual external providers/backups/device B03/B05 |
| A29 | Accessibility | Critical flows work with large text and VoiceOver, including selection alternatives | Native named controls, large-type test and non-drag span selection implemented | E05 simulator pending; VoiceOver/device B05 |
| A30 | Module settings | Independent toggles persist across devices; all four are enabled initially | test_all_module_selections_complete_with_canonical_scope and atomic preference conflicts | Server E01; native E05 pending |
| A31 | Module combinations | All 15 nonempty subsets preserve the fixed skill order and average only selected modules | test_all_sixteen_module_selections; all15 nonempty real-PG cycles | Verified E01 |
| A32 | No modules enabled | Structured practice and its reminders pause; no cycle or score is created; free conversation remains available | Empty scope no-cycle/no-score; free mode independent; reminder policy tests | Server E01; native reminders E05/B05 |
| A33 | Preference changes | New work uses current settings; existing cycles retain their required set and history, including failed results | test_preferences_cannot_erase_failed_required_module; snapshot and resume choice | Server E01; native E05 pending |
| A34 | Reactivation and mastery | Due history survives disabling; reactivation respects workload limits; a subset cannot claim all-four-skill mastery | test_disable_and_reenable_preserves_due_state; budget/mastery tests | Verified E01 |
| A35 | Recovery | A backup restores successfully and the team can recover a failed assessment queue | Worker lease expiry/recovery tests; actual local restore33tables/Alembic0005 in6.436s | Queue E01/local restore E07; staging PITR/RPO/RTO B03 |
