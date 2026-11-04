# Coverage: incomplete 3,000-entry production checkpoint

Dataset **zh-Hans-en-3000-0.1.0**, schema 0.1.0, specifications 1.1. Source frequency wordfreq 3.1.1 large Chinese; dictionary CC-CEDICT 2026-11-03T00:50:19Z. Mandarin/simplified/pinyin, English explanations and EN/ZH tasks.

**Authored release scope is not complete. Nothing is production-approved.**

3,000 ranked source-backed candidate records are present, with stable IDs through 10,000. Only 4 entries have 5 proposed taught senses, 8 patterns and 4 pronunciation records researched and authored. Another 2,996 entries need sense/POS/pronunciation/construction adjudication; exact future sense count is unresolved.Supporting entries are stored separately and do not count as release targets.

| Category | Required lower bound | Authored | Mechanical pass | Model reviewed with open editorial work | Human approved | Missing |
|---|---:|---:|---:|---:|---:|---:|
| listening | 36,000 | 48 | 48 | 48 |0| 35,952 |
| reading | 36,001 | 49 | 49 | 49 |0| 35,952 |
| speaking | 9,003 | 15 | 15 | 15 |0| 8,988 |
| writing | 9,004 | 16 | 16 | 16 |0| 8,988 |
| introduction | 3,001 | 5 | 5 | 5 |0| 2,996 |

Core total: **133** authored assets, **291** bilingual question sets. Reusable: 12 free-conversation plans, 8 feedback templates, 4 correction guides, 9 development rubric examples; all 33 mechanically checked and model-reviewed, 0 human-approved. No held-out evaluation or audio was generated.

At least **92,876 core assets remain missing** under current lower-bound inventories. Counts will increase when further senses/patterns are selected. The two supplemental assets are explicit requirements discovered by sequence testing, not credits toward other entries.

## Checks and practical limits

Draft structural checks pass for all 133 core assets: JSON Schema, IDs/relationships, source versions, exact source-row hashes, bilingual field structure, options/keys, UTF-16 spans, support annotations, declared exceptions, and duplicate-family checks.26 validator tests pass. All 75 prospective family-reservation checks pass across 5 taught senses × 15 nonempty module subsets, including three primary+two receptive replacements and intro exposure exclusion. Runtime must reserve those families; this is not learner-specific eligibility.

Independent agents reviewed every authored text and recorded defects/repairs. This is model review, not a qualified human sign-off or a measured provider-quality result. Full grammatical/sense annotation and source-backed lexical interpretation remain open. Reports preserve review hashes and revision lineage; later mechanical metadata changes are separately recorded.

Open requirements: all 9,000 HSK/proficiency mapping records are unresolved across explicitly separate candidate frameworks; all 2,996 remaining lexical inventories and 60 bounded lexical batches; contextual segmentation and sense disambiguation; canonical grammar bindings and learner-specific scaffolds; stronger transfer coverage for six instructional broad-present 今天 readings and one listening script; 因为 binding and rubric-score boundary adjudication in reusable development examples; qualified human review for every learner-facing record; rights/adapter acceptance. Listening additionally needs later audio production, pronunciation/timing/alignment checks.

Publication gate intentionally rejects this package. Source/entry/sense/pattern/modality quantities and missing work are machine-readable in manifests/scope.json, manifests/entry-inventory.jsonl, manifests/remaining-batches.json and reports/mechanical.json. Current exact asset IDs/revisions are in manifests/current-asset-inventory.jsonl.

See reports/checkpoint-policy.md and production-sizing.md: the full minimum entails more than 100 million generation tokens under stated assumptions; no unattended paid generation job or continued background run has been started. This is the precise session checkpoint, not a reduced release scope.

All original source snapshots, datasets, current asset records and revision archives are included in the private repository package or reproducible from its checksummed parts. The permitted CC-CEDICT gzip snapshot is reconstructed from source-snapshots/ using tools/materialize.py. No inaccessible workspace path is the sole copy of a deliverable.

Quantity convention: this checkpoint uses one primary assessed sense per authored asset. Required and missing counts are target-asset slots under that policy; genuine future multi-target assets can reduce unique file counts only when each target is explicitly assessed. Supporting appearances never satisfy quotas.
