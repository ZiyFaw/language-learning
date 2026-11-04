# Independent listening-script review — REVIEW-LISTEN-001

Reviewed all **48 revision-1 scripts and 144 bilingual question sets** for dataset `zh-Hans-en-3000-0.1.0`. The initial schema-inspection asset exposed its key; the other 47 assets were read with keys and explanations masked before comparison. All intended English answers matched; this does not cure the Chinese ambiguity identified below. Every record hash and review disposition is in the JSON report.

The scripts generally present plausible everyday dialogue with consistent Mandarin usage. Exact evidence quotes pass for all 144 questions. Estimated duration calculations correctly use 180 Han characters per minute and range from 15.33 to 22 seconds. These are text estimates excluding extra pauses, not measured audio. Actual voices, prosody and speaker recognition remain unverified.

Required repairs:

- `a-000001-listening-009/q2`: Chinese asks ambiguously who borrowed the bicycle, while English and the key ask who lent it. Specify 借给小方 to identify the lender.
- All 12 你 assets: the target question always selects the second/replying speaker. Vocatives and redundant first-person confirmations frequently reveal the answer without interpreting the target pronoun. Add contrasting referents/actions and vary the voice that uses the target.
- `a-000003-listening-007` and `008`: explicit “not one day” explanations reveal the broad-period answer. Revise toward contextual implications or retain only as scaffolded teaching.
- All 48 assets: keys repeat the same CAB/ABC/BCA sequence. Independent per-question permutations are needed.
- Four concrete cross-modal families need linking: kitchen task allocation, photograph beside a tree, progress in learning Chinese, and a shop changing over years. Exact listening/reading/productive IDs are in the JSON report.

Family review combined all 2,304 listening-reading sequence comparisons, manual inspection of the ten closest pairs, and productive scenario/reference summaries. It is not an exhaustive semantic uniqueness audit. Other umbrella and ownership scenes remain candidates for further family review.

Neutral speaker legends and distinct voices are necessary for pronoun-reference items. Their implementation must preserve listening as the assessed modality without revealing target answers. Token-level supporting-vocabulary and grammar scaffolds remain pending; no universal familiarity estimate is certified.

This is model review of authored drafts. Author repairs and coordinator integration checks are pending. No qualified human editorial approval or learner-facing publication approval is recorded.

## Revision 2 recheck

Read and independently solved all 15 content-changed assets (45 questions); all intended keys matched. The other 33 scripts, prompts and correct option texts were mechanically confirmed unchanged despite independent option permutations. All 144 exact evidence quotations and duration calculations pass; estimates now range from 15.33 to 25 seconds. The Chinese lender question and deterministic answer cycle are repaired. All 12 你 items now vary target position and contrast referents, but three retain a non-pronoun shortcut (002 warm-water cue, 008 charging cue, 012 reading-versus-drawing cue); focused repair requested. Broad-period 008 no longer gives a metalinguistic gloss. Item 007 remains scaffolded practice. Cross-modal family and final audio/difficulty integration remain pending.

## Revision 3 final question recheck

The three residual pronoun questions now ask ownership or assigned use directly, retaining contrasting speaker/addressee referents. Independently solved all nine questions across the three revised records before key comparison; all matched. All 48 scripts now have a completed linguistic model review with tracked repairs. The latest record hashes cover 45 revision-2 and three revision-3 assets. This accepts continued draft use, not publication: family isolation, final learner-specific scaffolding and actual audio review remain required. Item 007 broad-period 今天 should remain explicitly scaffolded until editorial review. Human approval is still pending.
