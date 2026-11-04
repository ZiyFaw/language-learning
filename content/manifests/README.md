# Content boundaries

`content.demo.load_demo()` produces two lexical entries and twelve generated development assets: five listening transcripts, five reading items, a speaking prompt and a writing task. They exercise IDs, selection, replacements and publication separation. They have **not** received qualified Mandarin review. Frequency ordering is synthetic. HSK is explicitly unmapped. No external dictionary or corpus was copied.

The `published` lifecycle value on these fixtures is only visible with an explicit development `allow_demo` selector. The production publication workflow rejects demo assets. The five listening fixtures have **no audio**; production validation rejects them. They must not be described as approved or usable listening lessons. Local speech synthesis may be used as a clearly labeled development preview, never as an audio quality approval.

Production imports need source license and attribution, actual corpus domain/date/normalization/tokenizer metadata, edition-specific HSK evidence, reviewed question localizations, a human Mandarin review and audio QC. No production curriculum is included. Server configuration must reject `allow_demo` in production.

The receptive demo assets now use distinct `-v2` IDs and version 2 with generated English/Chinese equivalent-question variants. Existing v1 asset rows and attempts remain untouched; rerun demo seed to add v2. These translations have not received qualified human review. Production Mandarin receptive validation requires both `en` and `zh` question forms. Variant text/options enter the immutable checksum, and human review must cover their equivalence; variants share the same answer positions and evidence.
