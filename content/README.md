# Mandarin content dataset — incomplete production checkpoint

Dataset **zh-Hans-en-3000-0.1.0**, draft interchange **0.1.0**. Mandarin, simplified Chinese, standard pronunciation/pinyin, English explanations, English/Chinese learner instructions. The selected scope remains **3,000 entries**; this does not complete the 10,000-entry expansion index.

See [coverage report](reports/coverage.md), [remaining batches](manifests/remaining-batches.json), [source selection](research/frequency/selection.md), [normalization decisions](research/normalization.md), [integration](integration/README.md), and [third-party notices](THIRD_PARTY_NOTICES.md).

## What this checkpoint contains

3,000 ranked, source-backed **candidate** entries and stable IDs through 10,000. Four entries have five source-backed draft sense objectives and eight usage patterns. The authored batch contains 48 listening scripts, 49 readings, 15 speaking briefs, 16 writing tasks and five introductions; 33 reusable records support conversation, feedback and rubric development. These counts are not publication approval or full-curriculum completion. No audio exists. HSK mappings remain unresolved.

Frequency: wordfreq 3.1.1 large Chinese bins. Dictionary: CC-CEDICT snapshot 2026-11-03T00:50:19Z. Exact source versions, artifact hashes and rights are in [source registry](manifests/sources.json). Common senses for 2,996 entries still need research. The 60 next lexical batches explicitly list their entry IDs; senses/patterns must be frozen before authoring. Minimum remaining counts increase if additional senses are selected.

## Reproduce checks after cloning

The private repository stores bounded, exact UTF-8 shards for large files, with an ordered SHA-256 manifest. They are actual committed data, not references to an inaccessible workspace. Reconstruct them first:

```sh
cd content
python tools/materialize.py
python -m pip install -r requirements.txt
python tools/test_validation.py
python tools/validate.py
python batches/reusable/validate.py
```

`validate.py` validates draft mechanics and reports incomplete inventory separately. `--publication` must fail: no qualified human approvals, incomplete scope, unresolved lexical/HSK work and no listening audio. JSON validity does not establish Mandarin quality. Review reports record model findings and repairs separately.

Do not rerun batch `build.py` over corrections: those scripts preserve the original authored revision. Repair scripts and revision archives preserve lineage. Current `assets.jsonl` files are canonical drafts. Reannotation uses committed observed scaffold evidence; a new batch may require retrieving the pinned dictionary with the hash guard. Any source update must become a new dataset version.

```sh
python tools/annotate.py
python tools/validate.py
python tools/export.py
```

Export produces a local review archive, not a publication. The permitted 3.98 MB compressed CC-CEDICT snapshot is preserved as exact base64 parts with checksummed reconstruction, below repository limits. Unselected source downloads are excluded; pinned package retrieval, checksums, attribution and exact selected source rows are included. The MDBG rolling URL may later change; the importer rejects a mismatch. The exact selected lexical evidence remains available in committed records even then.

No application contracts existed at the inspected main commit. This directory is an integration package on a dedicated branch, not a backend schema migration. The root application README and other application work are preserved. The user authorized this organized destination after the separate repository could not be created through the available connection.

## Publication gates still open

Complete the remaining source-backed sense inventories and written assets; resolve linguistic, grammar, segmentation, target-transfer and family-selection findings; verify HSK editions/rights; obtain qualified human editorial approval for the full pilot bank. Produce and review audio separately. Validate the application adapter, actual learner-knowledge suitability and held-out assessment quality. No model-review agreement simulates these gates.
