# Batch preflight proposal

This is a staging proposal for coordinator inspection; it does not replace the pinned validator or annotator. Run from the content directory:

```sh
python staging/TOOL-BATCH-PREFLIGHT-001/batch_check.py --batch staging/JOB/assets.jsonl
python staging/TOOL-BATCH-PREFLIGHT-001/batch_check.py --batch staging/JOB/assets.jsonl --job JOB --output preflight.json
python -m unittest discover -s staging/TOOL-BATCH-PREFLIGHT-001 -p 'test_*.py'
```

The default writes JSON to stdout only. An explicit output must be a new `.json` file directly inside the existing selected staging job; existing files cannot be overwritten. `--root` selects an alternate content root; `--publication` requests the validator's existing publication checks. The process exits 0 only when the validator passes and both extra finding lists are empty, 1 for findings, and 2 for invocation or execution failures. It does not record a pass, approval, or status on an asset.

The unchanged pinned validator runs as a subprocess with a temporary root containing links to the original input directories and a private reports directory. Its full issue list and mechanical/publication fields are included, with strict `field_coverage.check_assets` findings and contextual diagnostics. The aggregate coverage report is intentionally omitted from the compact result; the full validator still computes it. The helper records actual file hashes (including absent inputs as null), asset revisions, validator content hashes, and batch-file hashes. It does not copy the corpus or write canonical reports. The source tree must remain stable during a run; these are point-in-time hashes, not a filesystem snapshot.

Pre-annotation override checks use the actual `prepare_overrides` API and identify index, path, original override and error. Mirror and English metadata labels are candidates for review, not automatic deletion decisions. Post-annotation unresolved tokens and exceptions and overlaps between declared names and ranked bound tokens are contextual review findings; none chooses a meaning or changes annotations. The scoped regression recipes are specific test declarations and do not establish general Mandarin segmentation. Field coverage and the validator can report overlapping issues independently.

Tests use the existing production authoring fixture and the annotator's existing test fixture, in temporary roots. The integration test compares all validator issues against an independent real-validator run and verifies original assets and canonical report hashes remain unchanged. No production review records are created.

Iteration 2 adds diagnostic-only checks for token spans crossing the candidate boundaries 我|去, 三|个|人, 说|一|说, and the 先|进 boundary in the exact context 孩子先进教室. Each finding gives the field, one-based occurrence, UTF-16 span and crossed boundaries, candidate pieces and crossing token. The candidate pieces for the classroom context identify that one boundary only; they do not assert the segmentation of the surrounding words. These are prompts for contextual review, not universal segmentation or meaning rules: for example, 我去 may be an interjection. Existing lexicalized uses may therefore remain flagged without being errors. An already realized boundary produces no finding. No finding, or absence of a finding, establishes linguistic correctness. The helper's own file hash is included in `tool_sha256`.

Installation requires adapting `CONTENT = Path(__file__).resolve().parents[2]` for the new location: if placed in `content/tools/batch_check.py`, use `parents[1]`. The staged copy and original version are retained under `revision-v1/`; the coordinator owns installation and should rerun tests after relocation.
