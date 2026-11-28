# Independent lexical model review — REVIEW-LEX-001

Dataset `zh-Hans-en-3000-0.1.0`; 4 November 2026. This reviews another author's four curated entries and the coordinator's import. It does not approve the reviewer's own source-selection records.

The four curated entries (我, 你, 今天, 明天), five sense definitions, eight usage patterns and four citation-pronunciation records were reviewed in full. Core meanings and pinyin are supported by the inspected CC-CEDICT rows. 今天 calendar-day versus present-period senses are defensible and correctly separated; English I/me/my is treated as one reference sense with distinct constructions. Possessive omission and pronunciation claims remain explicitly editorial. All four Chinese/traditional identity mappings in this curated batch match the source.

Mechanical checks covered all 3,000 imported entries: retained source rows and hashes match the pinned CC-CEDICT snapshot, frequency keys/ranks/values match wordfreq's pinned Chinese data, teaching ranks are contiguous, and entry IDs are unique. These checks passed. Linguistic edge-case sampling covered 22 forms listed in the JSON report; it does not constitute full review of the remaining 2,996 entries.

The principal defect is the import's unqualified alternate-form union. `e000008` 了 lists 瞭 without restricting it to the liao readings; `e000347` 发 lists 發 and 髮 without fa1/fa4 bindings; `e000350` 干 combines several historical and pronunciation-dependent forms. Source rows remain preserved, so repair can remove the unsafe flattened projection without losing evidence. Mark these as unreviewed candidates or bind every accepted alternate to pronunciation/sense and relationship metadata before use.

Other findings: clarify that the actual eligibility regex excludes surname/crossreference-only rows rather than all proper names; reconcile nested and global HSK framework identifiers; simplify the Chinese learner definition of 你 if useful. Exact IDs, severity and corrections are in `lexical-review.json`. No fabricated HSK levels were found.

The curated core is acceptable for continued draft authoring. Construction and connected-speech assertions still require evidence or qualified editorial adjudication. No human approval was obtained, no learner-facing publication is approved, and no comprehension questions or held-out evaluation answers were inspected by this review.

## Repair verification

The coordinator repaired the alternate-form projection: uncurated `alternate_forms` is now empty, while `alternate_form_candidates` carries the form, numbered pinyin, source-row hash and unresolved mapping status. Rechecked `e000008`, `e000347` and `e000350`; the repair passed. The coordinator also clarified that geographic names remain eligible and only all-surname/crossreference gloss rows are filtered. These findings are resolved without changing frozen ranks. The 3,000 records are candidate vocabulary entries; only four have a curated sense inventory. HSK identifier consistency and editorial evidence remain open.
