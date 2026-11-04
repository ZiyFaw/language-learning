# Integration contract and publication boundaries

The application repository inspected at 1dbbe580eb8cf49cff46862cb600c1c966b5ad0f contains README.md only. There is no implemented schema to adapt. This package is a **draft content interchange**, not a competing backend API. Reconcile it through CONTRACT-02/03 when the application contracts exist. No migrations or application files are changed.

Map lexicon → Lexeme/LexicalForm; senses → Sense; pronunciations → Pronunciation; patterns → UsagePattern; frequency → FrequencyDataset/FrequencyEntry; hsk mappings → ProficiencyFramework/LevelMapping; assets → ContentAssetVersion/ContentTarget/QuestionVersion/ContentToken; review logs → ContentReview. Preserve IDs and immutable revisions. UTF-16 code-unit ranges are half-open. Changes require new revisions and retained supersedes lineage.

Load listening and reading independently by sense and module. A current cycle needs three unseen content families plus two eligible replacement families per receptive sense. A module absent from the learner's snapshot does not block another enabled module. Never serve another modality's exposed translation/story as unseen evidence. Introductions are exposure, free conversation awards no mastery, and the application owns scoring and termination.

Store server-only writing reference_response/reference_explanation, receptive answers/explanations and listening transcripts separately from pre-submission learner views. Reading text remains visible. Deliver bilingual learner prompts as requested. Support vocab and foundation allowances never imply learner mastery. Calculate familiar non-target token proportion against the actual knowledge snapshot at runtime.

Publication is blocked until lexical uncertainties and linguistic defects are resolved, rights are accepted, all applicable validation and coverage gates pass, and qualified human editorial approval is recorded. Listening additionally requires later audio production, timing, pronunciation, alignment and audio-quality checks. This workstream generates no audio. The full pilot bank requires human review; model review is not that approval.

Held-out evaluations are a separate future restricted collection. Reusable rubric examples here are development/training material and must never be represented as held-out evaluation. No provider accuracy thresholds have been measured.
