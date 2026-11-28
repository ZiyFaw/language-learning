# Restart this bounded assignment

This is an incomplete research checkpoint for e000506..e000510. It is not a content integration candidate. No lesson assets have been authored or accepted. Do not interpret a valid delivery manifest as completion, linguistic approval, or permission to import its research evidence.

The common production base remains `4b74a99aa07b5ddd8ff6ea357b440bb352835ad8`. The integration owner must first resolve IDENTITY-001 through a reviewed, versioned author/job binding amendment compatible with the common release. The existing scalar author identity cannot truthfully bind distinct bounded author workers. Do not patch the pinned validator, relabel workers as the lead, split this assignment into undocumented deliveries, or silently move this run to a newer base. Preserve consumed input hashes.

## Read-only verification

Run from a new isolated checkout. These commands preserve the original branch and materialize only a clean checkout:

```bash
git clone --branch content/mandarin-e000506-e000510-5dbb0394 https://github.com/ZiyFaw/language-learning.git /workspace/mandarin-e000506-e000510-restart
cd /workspace/mandarin-e000506-e000510-restart
git merge-base --is-ancestor 4b74a99aa07b5ddd8ff6ea357b440bb352835ad8 HEAD
python3.12 -m venv /tmp/mandarin-506-restart-venv
/tmp/mandarin-506-restart-venv/bin/python -m pip install -r content/requirements.txt
/tmp/mandarin-506-restart-venv/bin/python content/tools/materialize.py
/tmp/mandarin-506-restart-venv/bin/python content/production/parallel/verify_release.py
/tmp/mandarin-506-restart-venv/bin/python content/staging/parallel/range-e000506-e000510/5dbb03946b9e6cf573bd845b257d938b/verify_checkpoint.py --repo .
/tmp/mandarin-506-restart-venv/bin/python content/production/parallel/delivery.py content/staging/parallel/range-e000506-e000510/5dbb03946b9e6cf573bd845b257d938b/package --repo .
/tmp/mandarin-506-restart-venv/bin/python content/staging/parallel/range-e000506-e000510/5dbb03946b9e6cf573bd845b257d938b/TOOL-AUTHOR-IDENTITY-5dbb0394/regression_case.py
/tmp/mandarin-506-restart-venv/bin/python content/production/parallel/claims.py --repo . snapshot
```

The regression is expected to reproduce the unmodified v1 defect. Its PASS means the defect was reproduced, not that multi-author delivery is supported. If the branch has later amended dependencies, retain a separate checkout of the immutable release for historical input verification.

## Ownership and next production action

Read `ownership-release.json` and the fresh remote snapshot. This run's stopped ownership must not be treated as an active lease. A later run must claim the entire assignment through the documented protocol with a newly generated private identity, checking that no other run owns any of the five entries. A new claim never authorizes overwriting this run's records. Preserve these researched IDs and exact reviewed revisions through an integration-owner-approved reconciliation; do not independently reuse their reservations.

After the identity amendment is approved, the first mutation is generating a fresh private identity outside Git:

```bash
/tmp/mandarin-506-restart-venv/bin/python content/production/parallel/claims.py identity --output /tmp/mandarin-506-restart-identity.json
/tmp/mandarin-506-restart-venv/bin/python content/production/parallel/claims.py --repo . snapshot
```

Use the resulting non-secret run ID, exact fresh snapshot SHA and token file with the release-documented `update claim` command for `range-e000506-e000510`. These values cannot be frozen in this checkpoint because a future ownership snapshot is not yet observable. Never print or commit the token. If another owner is active, stop and follow documented recovery; elapsed time is not permission.

Reconcile the completed lexical reviews and freezes in `checkpoint.json`, then create an objective-specific family plan and bounded lesson jobs for the unfinished first cohort. Allocate lesson/family IDs only from the exact entry subpools. The known five selected senses require 65 assets; none exist yet. Resolve the husband/neutral-tone inventory question for 男人 via a centrally versioned permitted evidence addition before whole-entry completion. Keep citation and contextual pronunciation separate. Do not characterize the unresolved candidate as rare or nonexistent.

Finish the first cohort before opening 结束 and 非. Both later entries still need lexical research and independent review, including the pronunciation/sense/construction distinctions for 非. The total full-range requirement is not final: it is at least 91 assets given one minimum objective for each unopened entry, and may increase with supported senses or requirements. Preserve all supported common meanings and important patterns.

For each accepted objective: generate initial quantities, annotate, mechanically validate in the release's disposable overlay, independently review (blind A then keyed B for receptive tasks), repair exact revisions, evaluate all 15 module combinations, and deliver only exact accepted revisions. Neither initial-primary nor full-reserve readiness has been established. Human approval, audio and publication have not occurred.
