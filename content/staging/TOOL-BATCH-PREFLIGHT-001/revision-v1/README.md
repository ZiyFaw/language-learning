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
