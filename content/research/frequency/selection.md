# Frequency source selection — SOURCE-FREQ-001

Research version: `freq-research-1.0.0`. Retrieved 4 November 2026. This is a source decision, not editorial approval of a curriculum.

Select **wordfreq 3.1.1, large Chinese list** as the reproducible mixed-domain ranking. The actual installed Chinese data member has SHA-256 `e079d7aaff1cfb92874850cb3ffbc7b611af939d9d671c1cbda932d968467cdd`; the package wheel is pinned separately in `evidence/wordfreq-release.json`. This combines written-domain data with subtitle and social-language proxies. It is neither a universal ranking nor a measurement of spontaneous Mandarin speech.

| Candidate | Evidence actually inspected | Fit and decision |
| --- | --- | --- |
| wordfreq 3.1.1 | Installed data, package code and full METADATA license/source/normalization sections; PyPI release metadata | Selected: reproducible, broad, supports expansion; carries CC BY-SA attribution and normalization caveats |
| SUBTLEX-CH 2010 | Primary paper methods, university download page, actual WF ZIP and text table | Valuable spoken-style comparison; narrower scripted/translated subtitle domain; standalone commercial table rights not independently cleared |
| Leipzig Chinese | Primary download and terms endpoints attempted | Not selected: both return Anubis access challenge; exact artifact and license unverified; conflicting third-party summaries are not clearance |

## Ranking and canonicalization

Read `get_frequency_dict('zh', wordlist='large')` or the package frequency bins, retaining iteration order, source key, source rank and estimated frequency. Do not query arbitrary phrases through `word_frequency` to manufacture observed phrase counts: its multi-token calculation is an estimate. Equal-frequency words occupy alphabetically ordered bins; the source's order is a deterministic tie-breaker, not a measured frequency distinction.

The downstream eligibility rule proposed to the coordinator is: require a Han-script source key with independently attested simplified dictionary headword; exclude unambiguous name-only records; retain a reason for every exclusion and assign a separate teaching-order rank. Do not merge homographs or polyphonic records merely because they share a frequency key. Ambiguous cases need editorial review; a valid dictionary lookup does not prove a form is a suitable beginner learning unit. This report does not allocate canonical entry IDs or silently change the coordinator's frozen inventory.

The package normalizes traditional characters context-independently. Preserve its original keys as provenance, but never advertise them as verified simplified spellings. Its Chinese source mix includes Jieba frequencies with upstream-acknowledged unknown provenance. Exact historical tokenizer versions and corpus sampling periods are not fully recovered; fields remain unresolved rather than invented.

## Rights and attribution

The package distinguishes Apache-2.0 code from CC BY-SA 4.0 data. Preserve the full `evidence/wordfreq-3.1.1-METADATA` attribution and source citations, the license, modification notice, and source ID with derived rankings. Credit OpenSubtitles and Cai/Brysbaert; explicitly state SUBTLEX is freely available. The package records the maintainer's permission to include SUBTLEX for any purpose; this is not an independently obtained permission to republish a standalone SUBTLEX corpus.

Current upstream README (read separately from the 3.1.1 package) explicitly objects to CSV conversion even with external credits. Do not ship a bare CSV. Maintain executable derivation, package dependency and an attribution-bearing data package. Final distribution-format treatment needs documented review before publication; this research does not simulate legal approval. Creative Commons ShareAlike does not itself require making private internal work public.

The primary SUBTLEX paper is CC Attribution. Its direct site describes research use. We do not infer standalone table commercial rights from that article or from third-party applications' license statements. No original movie subtitles were downloaded. The comparison ZIP remains a local research snapshot, excluded from Git; its stable retrieval URL, checksum and minimal inspection record are committed.

## Reproducibility and unresolved items

`python research/frequency/retrieve.py` downloads only pinned public package and comparison artifacts, verifies hashes, and verifies the Chinese package member. It refuses silently changed bytes. The selected source can therefore be restored without depending on `/tmp/content-deps`. Install `wordfreq==3.1.1` in a controlled environment for the coordinator's import pipeline; original corpus regeneration is a different and currently incomplete reproducibility claim.

No new corpus blending was performed. Any source update, changed eligibility policy, or re-ranking requires a new dataset version and migration report. Before publication resolve the export-format interpretation, historical tokenizer uncertainty as appropriate to the product, and source provenance limitations. Direct SUBTLEX and Leipzig are not production dependencies.

Primary references: [wordfreq 3.1.1](https://pypi.org/project/wordfreq/3.1.1/), [wordfreq upstream](https://github.com/rspeer/wordfreq), [SUBTLEX-CH primary article](https://doi.org/10.1371/journal.pone.0010729), [university downloads](https://www.ugent.be/pp/experimentele-psychologie/en/research/documents/subtlexch/overview.htm), [Leipzig terms](https://wortschatz.uni-leipzig.de/en/usage).
