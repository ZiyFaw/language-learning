# Independent validator review — QA-TOOLS-001

The 12 existing mutation tests pass, including UTF-16 surrogate boundaries. The reviewed validator still has false-completion and publication-evidence gaps. This is an independent **model code review**, not production approval or a linguistic review. Exact reviewed file hashes and reproducible probes appear in `validator-review.json`.

The highest-priority defects are:

1. Required reusable content is excluded from overall completeness.
2. A required usage pattern with no assessed assets does not prevent completion.
3. Publication approval relies on self-asserted status strings, without a review record bound to the asset revision and qualified human identity.

Additional defects concern missing-entry lower-bound counts, crashes on schema-invalid containers, token-to-entry form consistency and incompatible punctuation coverage conventions between the annotator and validator. All findings were sent to the validator owner for repair. The owner fixed the initial acceptance of `UNRESOLVED` glosses during review; the latest probe observed an `unresolved_annotation` error.

Do not infer that current drafts were falsely approved: their statuses remain pending and incomplete. These findings concern the reliability of the gate as production proceeds. Re-run the mutation probes after fixes and preserve the final regression evidence.

## Repair recheck

The owner repaired QA-T01 through QA-T08. The independent recheck inspected the revised code and ran the expanded mutation suite: **23 tests passed**. The JSON report records final reviewed hashes and specific repairs. Publication now requires an approval evidence record tied to content hash and revision; this is not a human sign-off. No human approval exists in this workstream. The original findings remain above as lineage.
