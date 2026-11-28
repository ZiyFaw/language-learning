# Lexical and HSK source selection — SOURCE-LEX-001

Research date: 2026-11-04. This report distinguishes inspected data from candidate discoveries. It grants no human editorial approval.

## Selected dictionary

Use `cedict-20261103` as the draft lexical evidence baseline. The actual gzip export was downloaded by the coordinator and inspected offline. Its header identifies CC-CEDICT 1.0, MDBG, 125,360 entries, and timestamp `2026-11-03T00:50:19Z`. Gzip SHA-256 is `2ec9a065cee371c2ee6a75adda056deef979ee336a7ae45b3d25f2ef2e6d427f`. The snapshot and parsed header are retained in this directory. The source URL is mutable; retrieval must compare the checksum and reject future changed bytes as this version.

Primary documentation inspected through the web tool: [MDBG download page](https://www.mdbg.net/chinese/dictionary?page=cedict) and [CC-CEDICT project home](https://cc-cedict.org/wiki/). Both state CC BY-SA 4.0. MDBG explicitly permits commercial and noncommercial use subject to attribution and ShareAlike. The coordinator also retained the MDBG page, SHA-256 `8ff47e6817b1c6aa62ef516b2629fddc5b64afb25aad5e41afa86e1e7f04914c`. Retrieval of the Creative Commons deed by the coordinator returned HTTP 403; the dictionary header and primary publisher documentation independently identify the license. Full legal-code inspection and release compatibility review remain outstanding.

Attribution should credit CC-CEDICT contributors, MDBG, and the original CEDICT attribution retained in the export; link the dictionary and [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); identify changes. Distributed adapted dictionary data must observe ShareAlike. The independent authored scenarios must be labeled as newly generated material, not sentences quoted from or endorsed by CC-CEDICT. Do not infer that these data terms force unrelated application source code under the same license. Determine adaptation boundaries before publication.

The MDBG website footer prohibits automated/scripted access. This work uses its explicitly offered downloadable dictionary export, not repeated scraping of dictionary lookup pages. Preserve the source snapshot and use it locally.

## Lexical limits and import rules

This is a community dictionary, not a frequency ranking or a frequency-of-senses corpus. Each source row has traditional form, simplified form, numeric-tone pinyin, and slash-separated gloss material. Slash fields are not a ready-made authoritative sense inventory: they include gloss alternatives, cross-references, labels, and usage notes. A separate reviewed sense-allocation pass is necessary.

Keep complete rows and source line numbers. Preserve homographs with different pinyin and distinguish variants and names; do not merge on simplified spelling alone. Citation pinyin does not settle tone sandhi, contextual readings, or register. POS, constructions, collocations, uncommon-sense deferral, and learner explanations are editorial or unresolved unless the specific source row explicitly supports them. There is no source sense frequency to attach to an entry rank.

`batch-0001-evidence.json` records exact source lines for 我, 你, 今天, 明天. It intentionally includes a variant-related row sharing the simplified form rather than silently collapsing it. The coordinator's canonical IDs remain authoritative.

## HSK editions — unresolved mapping

No authoritative HSK vocabulary appendix was successfully retrieved and inspected in this research task. All word-level classifications must remain `unresolved`, not `not_listed` and not inferred levels.

Three independent edition slots are necessary:

- Legacy six-level HSK, commonly described as the 2010-era system. Exact official inventory and rights remain unresolved.
- `GF0025-2021`, the International Chinese Language Education proficiency grading standard. The official Ministry of Education landing page was discovered; it identifies 2021 publication and 2021-07-01 implementation. Its vocabulary appendix was not inspected. This is a standard, not automatically the contemporary HSK exam list.
- The current HSK syllabus candidate discovered at the official [syllabus page](https://www.chinesetest.cn/syllabus), with search-index metadata identifying 2025-11 publication and 2026-07 implementation. Those dates are candidate metadata until the official PDF cover is inspected. The coordinator's official HSK page request returned HTTP 403. Do not rely on third-party transcriptions as primary evidence or silently label them official.

Source records preserve these distinctions and missing artifact checksums explicitly. Government or official publication is not evidence of an open redistribution license. Before deriving an HSK mapping, obtain the exact official artifact, record its checksum, inspect the complete vocabulary inventory and edition, determine reuse rights, and review transcription ambiguity.

## Unresolved handoff

1. Full Creative Commons legal-code inspection and adapted-data packaging review before distribution.
2. Qualified Mandarin review of source segmentation, sense splitting, pronunciations, and authored usage.
3. Official legacy, 2021-standard, and current-exam HSK inventories and their reuse rights.
4. Source limitations mean CC-CEDICT alone cannot certify all curricular constructions or contemporary sense priorities.

The retained snapshot supports reproducible dictionary evidence. It does not certify the generated curriculum, frequency ordering, HSK membership, or publication readiness.
