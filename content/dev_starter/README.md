# Development starter content

This package makes the 50 existing draft entries **e000601–e000650** available
for private prototype rehearsal. Each entry contains the original introduction,
one listening script/question, one reading passage/question, one speaking cue,
and one writing task. It is not a production curriculum or mastery assessment.

The source is [PR #68](https://github.com/ZiyFaw/language-learning/pull/68), pinned
to commit `31a84a9921247ea58f27949a4751641fb0e10402`. The generator verifies the
source delivery manifest and every bundle before copying the authored content.
Source revisions, objective evidence, annotations, families, review labels,
instructions, hidden references and rubrics are retained in `catalog.json`.
API delivery must filter hidden reference fields before a response is submitted.

All 50 listening scripts have checked-in Mandarin MP3s generated with
`gTTS==2.5.4`, language `zh-CN`. Normal application startup needs neither gTTS nor
an internet connection to the speech service. Audio is synthetic and has not had
human pronunciation review. The generator verifies every file with ffprobe and
ffmpeg; the catalog binds each MP3 checksum to its exact script checksum.

The source delivery quarantines **e000606, e000607 and e000618**. They remain
visible as quarantined entries and are excluded from default practice. Seven further
entries retain pending independent-review labels; the other 40 have bounded
model-audit passing evidence. None has qualified human approval. The inherited
source cohort gate is not relabelled as passed by this development export.

## Verify without network access

From the repository root:

```sh
uv run python scripts/content/build_dev_starter.py --check
```

This is also run by the Windows development helper. It verifies exactly 50
entries, all 250 draft records, question/answer structure, fixed quarantine
labels, safe audio paths, file checksums and script checksums. It does not need
ffmpeg and does not make any network requests.

## Rebuild from the immutable source

Use a scratch directory outside the repository for the source export:

```sh
git fetch origin 31a84a9921247ea58f27949a4751641fb0e10402
mkdir -p ../starter-source
git archive 31a84a9921247ea58f27949a4751641fb0e10402 content/staging/parallel/range-e000601-e000700/90533a6e2fa45b74784356e32406da80 | tar -x -C ../starter-source
uv run python scripts/content/build_dev_starter.py --source-root ../starter-source
```

This reconstructs the catalog while reusing checksum-verified audio. To generate
new audio, install ffmpeg/ffprobe and run with the optional pinned generator:

```sh
uv run --with gTTS==2.5.4 python scripts/content/build_dev_starter.py --source-root ../starter-source --generate-audio
```

Generation sends only the authored listening scripts to the speech service. It
does not send learner submissions or use an API key. The upstream speech service
may change or throttle; the checked-in audio is the reproducible playback input,
and rerunning synthesis is not expected to produce byte-identical audio.

See [NOTICE.md](NOTICE.md) for lexical-source attribution.
