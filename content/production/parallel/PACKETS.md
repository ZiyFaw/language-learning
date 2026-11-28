# Parallel review packets

Use `production/parallel/production_packets.py` from the content root for a run-owned packet. It preserves the existing packet and envelope formats and the existing tool remains unchanged. The coordinator must verify the active claim against the immutable release and ownership ledger before supplying the exact assignment ID and run ID; this helper does not authenticate ownership. Add `"parallel_scope": {"assignment_id": "wave-...", "run_id": "..."}` to the normal prepare spec described in `production/packet-tooling.md`. Each author envelope must name a nonempty worker identity distinct from the reviewer; each source asset must be allocated to exactly one author job, match that job’s targets, and come from a path owned by that job. Its output is `staging/parallel/<assignment_id>/<run_id>/<job_id>/`, relative to the content root. Save the printed assignment hash in trusted coordinator evidence.

```sh
python production/parallel/production_packets.py --root . --write prepare staging/parallel/ASSIGNMENT/RUN/spec.json
# Reviewer writes and durably saves answers_A.json in the resulting job directory.
sha256sum staging/parallel/ASSIGNMENT/RUN/JOB/answers_A.json
python production/parallel/production_packets.py --root . --write reveal staging/parallel/ASSIGNMENT/RUN/JOB/assignment.json TRUSTED_ASSIGNMENT_SHA --answers-sha256 TRUSTED_ANSWERS_SHA
```

Reveal requires both trusted hashes, verifies all original pins and complete answers, and exclusively creates the keys and Phase B inputs and assignment. Preserve the assignment, answer and all reveal outputs with their hashes in the delivery. For a receptive repair, invoke `recheck` using the Phase B assignment and its trusted hash after reveal, then use each resulting recheck assignment for the next round. Productive repairs can start from their original assignment. Paths inside all files remain content-root-relative; package paths add `content/`. No claim, report, acceptance, or mechanical validation is created by this helper. The coordinator must check that the frozen owned path agrees with the delivery's verified assignment and run, and must pin the versioned helper as a release dependency.
