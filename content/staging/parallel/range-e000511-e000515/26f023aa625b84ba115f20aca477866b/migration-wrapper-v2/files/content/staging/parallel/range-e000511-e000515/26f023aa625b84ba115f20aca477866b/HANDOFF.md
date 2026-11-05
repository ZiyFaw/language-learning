# e000511–e000515 incomplete checkpoint

Production stopped on two indispensable shared delivery dependencies. No entry or initial written bank is complete. This is research evidence and a restart checkpoint, not accepted lesson content or a standards amendment.

Pinned release: `4b74a99aa07b5ddd8ff6ea357b440bb352835ad8`. Branch: `content/mandarin-e000511-e000515-26f023aa`. Draft PR: https://github.com/ZiyFaw/language-learning/pull/61. Run: `26f023aa625b84ba115f20aca477866b`. The token is kept outside the repository; only its SHA-256 is recorded.

| Entry | Form | Source rank | Current state |
|---|---|---:|---|
| e000511 | 书 | 532 | Reviewed proposal; inventory unresolved |
| e000512 | 亦 | 533 | Reviewed proposal; inventory unresolved |
| e000513 | 别 | 534 | Reviewed proposal; inventory unresolved |
| e000514 | 努力 | 535 | Not opened; cohort blocked |
| e000515 | 只要 | 536 | Not opened; cohort blocked |

At least **65 written assets remain**: 15 listening, 15 reading, 15 speaking, 15 writing, and 5 introductions. That is a baseline lower bound; supported polysemy will increase the final quota. Lesson generation, lesson mechanical validity, independent lesson review, accepted drafts, integration, human approval, publication and audio are each **0**. Initial-primary and full-reserve readiness are both false. `family-readiness.json` records all 15 nonempty modality combinations as unavailable with the empty bank.

Three entries have independently reviewed lexical research: 16 proposed senses, 15 patterns and 6 pronunciation records. Review results are not authoring freezes or complete entry approvals:

- e000511: changes_required; limited planning senses s000485; ready patterns p000961, p000962, p000963. Accept the common standalone book noun and its limited constructions for draft planning. All five proposed source senses have defensible bilingual definitions and all source glosses are accounted for. Retain the selected letter/document/write meanings, but their whole-word versus bound-element assessment boundary remains unresolved (R511512-BOUND-TARGET). Accept the specialist title deferral. This accepted book subset does not finalize the full entry.
- e000512: frozen_for_draft; limited planning senses s000505; ready patterns p001001. Accept additive 亦 as a formal/literary written adverb in subject + 亦 + predicate with a clear additive context. The one pinned headword sense is accounted for. p001002 is valid companion idiom evidence but excluded from accepted target patterns pending R511512-IDIOM-TARGET. This narrow draft decision does not finalize every proposed pattern or publication readiness.
- e000513: frozen_for_draft; limited planning senses s000525, s000526, s000527, s000528, s000529, s000530; ready patterns p001041, p001042, p001043, p001044, p001045, p001046, p001047. Accept the six selected source-backed semantic groups and all seven constrained patterns as a limited lexical draft subset. All English/Chinese definitions and reading-specific traditional mappings are acceptable within declared scope. Separation/category are morpheme recognition only. Literary/dialect/surname deferrals are accepted; bie4 usage remains blocked. The inventory is complete as a source disposition ledger, while whole-entry pedagogical finalization and production remain unresolved.

All original author and reviewer bytes remain in their job directories. `id-usage.json` records every consumed proposed ID and the bounded worker allocations against the centrally reserved pools. No asset or family ID was used. Do not reassign proposed IDs to unrelated meanings. No repair/revision or superseded lesson asset exists.

D-1 is the unconditional single-author-identity delivery rule; distinct actual author envelopes are rejected. Removing that equality without replacing per-asset independence checks would weaken the review gate. D-2 is the mismatch between mandatory packet-helper output paths and run-owned delivery paths. The four-case regression uses unchanged pinned tools and real helper preparation; the relocation case is a binding proxy, not a completed accepted-review/import rehearsal. Manual same-format records are structurally possible, but no documented conforming substitute was established. The integration owner must demonstrate a conforming workflow or issue a reviewed, versioned amendment with migration; this run did not alter a validator or silently change release.

See `TOOL-DELIVERY-26f023aa/findings.md` and its executable regression for exact lines and proposed central tests. Independently observed PRs #60 and #62 report the same author-identity limitation. Current main, PR58 recovery branch and integration head were unchanged when rechecked; no new common amendment existed.

Startup checks passed: reconstruction/source checksums, release pins, 43 protocol tests and 118 existing tests. Both current full specification Pages matched committed snapshots byte-for-byte; 14 implemented-contract context files matched the pinned main commit. `local-evidence-checks.json` verifies all actual job envelopes, source rows, ID subpools and exact review-output bindings. `package-validation.json` reports the unchanged delivery validator result. These checks do not establish linguistic approval of future lessons.

The delivery contains **evidence only**, with null lexical import sections and no assets. Its formal `progress.required=0` derives from no frozen import objectives, not zero remaining assignment work. The complete research sense inventory and review objections are preserved in `checkpoint.json` and the original reports; no common meaning was relabeled rare to fit the delivery schema. All five formal inventories remain unfinalized and explicitly blocked.

Ownership: `ledger.json` is the local coordinator state. `ownership-final.json`, when present, is the remote CAS release receipt; it supersedes the initial working snapshot in `startup/`. A stopped incomplete run releases from its actual `working` state only after the safe checkpoint is committed and pushed, as required by `content/production/parallel/README.md:69`. No incomplete package is submitted as integration-ready. Every worker handoff has been preserved, and no worker has a remaining execution lease.

Restart inspection in a new checkout (commands do not authorize a new release or claim):

```sh
git clone --branch content/mandarin-e000511-e000515-26f023aa https://github.com/ZiyFaw/language-learning.git /workspace/mandarin-e000511-e000515-restart
cd /workspace/mandarin-e000511-e000515-restart
python3.12 -m venv /tmp/mandarin-511-restart-venv
/tmp/mandarin-511-restart-venv/bin/python -m pip install -r content/requirements.txt
cd content
/tmp/mandarin-511-restart-venv/bin/python tools/materialize.py
cd ..
/tmp/mandarin-511-restart-venv/bin/python content/production/parallel/verify_release.py
/tmp/mandarin-511-restart-venv/bin/python content/production/parallel/delivery.py content/staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b/delivery --repo .
/tmp/mandarin-511-restart-venv/bin/python content/staging/parallel/range-e000511-e000515/26f023aa625b84ba115f20aca477866b/TOOL-DELIVERY-26f023aa/regression.py
/tmp/mandarin-511-restart-venv/bin/python content/production/parallel/claims.py --repo . snapshot
```

After an explicit central protocol resolution, use its documented identity/claim procedure with a new unique run, private token, exact freshly observed ownership SHA, and an isolated branch. Inspect all former outputs and compare historical hashes against this immutable release. The old run is not resumed after release; never overwrite another active claim or silently repin prior jobs. Preserve the reviewed first-cohort proposals, resolve lexical target/compound and contextual construction findings with fresh review, freeze bounded objectives and families, then complete their written banks before opening 努力 and 只要. Human approval is a later publication gate and did not cause this drafting stop.

Out-of-scope file changes: none. Costs and usage are unavailable and remain null. No audio, merges, publication, spending or visibility changes occurred. Production execution has stopped; final checkpoint and release receipts are the durable restart state.

Final ownership receipt: released at `5a7dd7e1aed1c49b4a5e9d7f8db768e5db93a5ea` from state `working`, after safe checkpoint `bd0e9936ab81b1ff566501f9fc9c35a01386d04a` was pushed. Readback verified status `released`. All five workers completed; execution is stopped and no background production remains.
