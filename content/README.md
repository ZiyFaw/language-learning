# Mandarin content dataset — incomplete production checkpoint

Dataset **zh-Hans-en-3000-0.1.0**, draft interchange **0.1.0**. Mandarin, simplified Chinese, standard pronunciation/pinyin, English explanations, English/Chinese learner instructions. The selected scope remains **3,000 entries**; this does not complete the 10,000-entry expansion index.

See [coverage report](reports/coverage.md), [remaining batches](manifests/remaining-batches.json), [source selection](research/frequency/selection.md), [normalization decisions](research/normalization.md), [integration](integration/README.md), and [third-party notices](THIRD_PARTY_NOTICES.md).

## What this checkpoint contains

3,000 ranked, source-backed **candidate** entries and stable IDs through 10,000. Twelve entries now have 20 source-supported draft teaching objectives; their complete sense inventories remain unfinalized. The canonical corpus contains 63 listening scripts, 64 readings, 21 speaking briefs, 22 writing tasks and seven introductions (177 written assets). Of these, 44 have accepting independent model reviews bound to the exact current revision and content hash, and 162 pass the current mechanical checks. Fifteen legacy speaking briefs fail the stricter Chinese-field checks. Another 33 reusable records support conversation, feedback and rubric development. No qualified human approval or audio exists; HSK mappings remain unresolved.

Frequency: wordfreq 3.1.1 large Chinese bins. Dictionary: CC-CEDICT snapshot 2026-11-03T00:50:19Z. Exact source versions, artifact hashes and rights are in [source registry](manifests/sources.json). Another 2,988 entries have no frozen taught objectives. Under the revised initial policy, at least 39,013 written-content slots remain; this authored-slot deficit is not an accepted-draft deficit. Requirements increase when additional senses are selected. The complete 人 sense-specific set has 31 accepted drafts, with reviewed family links and all 15 full structural module combinations passing. The 我们 bank has 13 individually accepted assets and all 15 initial-primary module combinations pass after a reviewed story replacement. Its two receptive replacement families remain absent; only the three productive-only combinations pass the full reserve gate. These draft objectives do not complete the selected corpus. See [production queue](production/README.md) and [restart state](production/restart-state.json) for current bounded work. Production is stopped at the user's request; no unattended process is running.

The user revised initial production to **three listening and three reading assets per taught sense**, retaining three speaking briefs, three writing tasks and one introduction. Existing additional requirements and surplus assets are preserved. All 3,000 entries and their selected common senses remain in scope. Three primary receptive assets alone do not provide the application's two replacement families; full serving and publication gates remain separate. See the [throughput assessment](production/throughput-assessment.md) for the evidence, adopted changes and measurement limits.

## Reproduce checks after cloning

The private repository stores bounded, exact UTF-8 shards for large files, with an ordered SHA-256 manifest. They are actual committed data, not references to an inaccessible workspace. Reconstruct them first:

```sh
cd content
python tools/materialize.py
python -m pip install -r requirements.txt
python tools/test_validation.py
python -m unittest discover -s tools -p 'test_*.py'
python tools/checkpoint.py
python batches/reusable/validate.py
```

`validate.py` validates draft mechanics and reports incomplete inventory separately. `--publication` must fail: no qualified human approvals, incomplete scope, unresolved lexical/HSK work and no listening audio. JSON validity does not establish Mandarin quality. Review reports record model findings and repairs separately.

Do not rerun batch `build.py` over corrections: those scripts preserve the original authored revision. Repair scripts and revision archives preserve lineage. Current `assets.jsonl` files are canonical drafts. Initial annotation is explicitly scoped to an unreviewed staging batch, uses the pinned dictionary as unselected evidence, and requires local contextual decisions. The historical gloss cache is not lexical authority. Reviewed content changes require a new revision and recheck. Source updates require versioned provenance and rights decisions.

```sh
python tools/annotate.py --cedict research/lexical/snapshots/cedict-20261103.txt.gz --batch staging/<selected-job>
python tools/field_coverage.py --batch staging/<selected-job>
python tools/export.py
```

Export produces a local review archive, not a publication. The permitted 3.98 MB compressed CC-CEDICT snapshot is preserved as exact base64 parts with checksummed reconstruction, below repository limits. Unselected source downloads are excluded; pinned package retrieval, checksums, attribution and exact selected source rows are included. The MDBG rolling URL may later change; the importer rejects a mismatch. The exact selected lexical evidence remains available in committed records even then.

The implemented application contracts were reinspected on merged `main` at `04815f7`, following the initial engineering handoff. The exact commit, full-specification checksums and contract delta are recorded in [the inspection receipt](production/decisions/main-contract-reinspection-20261104.json). The interchange requires the documented adapter work in [integration](integration/README.md), including family alias resolution and runtime reservation against actual exposure history. This branch changes only `content/`; application files and migrations remain outside the production workstream.

## Publication gates still open

Complete the 3,000-entry source-backed sense inventories and written assets; resolve linguistic, grammar, segmentation, target-transfer and family-selection findings; verify HSK editions/rights; obtain qualified human editorial approval for the full selected corpus. Produce and review audio separately. Validate the application adapter, actual learner-knowledge suitability and held-out assessment quality. Model agreement does not establish these gates.
