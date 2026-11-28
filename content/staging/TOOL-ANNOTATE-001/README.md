# Proposed contextual annotation overrides

This is a proposed replacement for `tools/annotate.py`, to be integrated by the root worker. The CLI and generated annotation structures are unchanged. Authors or reviewers must make the segmentation decision; an override is not linguistic or human approval and does not choose a lexical sense. Revise the asset before adding or changing overrides, since this top-level metadata changes its content hash and existing review evidence may no longer apply.

Add an optional top-level `annotation_overrides` list to an asset. Each entry has exactly these keys:

```json
{"field_path":["text"],"surface":"我去","occurrence":1,"pieces":["我","去"],"reason":"context-specific segmentation decision","review_reference":"reference to decision"}
```

`field_path` is `["text"]` for canonical text, or exactly the path emitted in `field_annotations` for a Chinese field, such as `["payload","questions",0,"prompt","zh"]`. The positive one-based `occurrence` counts exact, case-sensitive matches in that field from left to right, including overlapping matches. Nonempty pieces must concatenate exactly to the surface and cannot contain whitespace; each piece becomes one token. Reason and review reference must be nonempty strings. Paths, shape, occurrence, pieces, and overlaps between overrides in the same field are validated; invalid or stale data raises `ValueError`. If an edit leaves the same occurrence and surface in place but changes its meaning, authors must review the decision again; exact matching cannot detect semantic staleness.

Chinese `payload.common_mistakes[].mistake` and `.correction` strings are included as fields, alongside existing `zh` and `meaning_zh` fields. `acceptable_patterns` templates and other English metalanguage are not automatically treated as Chinese prose, even when they contain Chinese; other unrecognized field names remain outside automatic field discovery.

Explicit spans take precedence over overlapping legacy repairs, and dictionary matches cannot cross a forced boundary. Unrelated occurrences and fields keep normal segmentation. Existing automatic context-review status remains in place. Token offsets remain UTF-16 half-open. No semantic decisions are supplied by this proposal.

Run `python -m unittest discover -s staging/TOOL-ANNOTATE-001 -p 'test_annotation.py' -v` from the content directory. The staged copy expects to be installed at `tools/annotate.py` for normal CLI use; tests use an isolated temporary content root.
