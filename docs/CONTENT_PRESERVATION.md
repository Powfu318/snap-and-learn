# Content preservation

The collection preserves all file content from these captured source heads: `main`, `codex/character-studio`, `math-video-manim`, `math-video-generation`, and `science-video`. Exact commit IDs are in [source-branches.json](source-branches.json).

## Method

- Original source branches remain intact. Their commits are retained as ancestors through actual Git merges.
- All 9,323 file entries across the five source snapshots map to identical Git blobs and original file modes. This count includes shared files repeated across branches; it is not a count of unique files.
- Photo-reader, Character Studio, Manim and science source trees stay at their existing paths with unchanged source bytes.
- The themed math branch's nine root Python files move into `math-video/math_video/`, its requirements into `math-video/`, and the original Toby JSON into `math-video/examples/`. Content bytes are unchanged.
- All five original root READMEs are retained verbatim under [source-readmes](source-readmes/). A new root overview and corrected math guide organize the submission without discarding the original wording.
- One older `age-adherence/src/guardian_eval.py` from the themed math branch differs from the newer main version. Its exact old blob is retained at `docs/source-snapshots/math-video-generation/age-adherence/src/guardian_eval.py`; the current photo-reader version remains active.
- Supplemental math/science videos are copied unchanged from previously extracted original presentation payloads, with their [provenance](../demos/provenance.json). Existing module videos are preserved and linked in place.

## Recheck

From the repository root, with a normal Git clone containing merge history:

```sh
python3 scripts/verify_preservation.py
```

The verifier compares every recorded source tree entry, destination blob and file mode, and confirms source commit ancestry. Before a commit, maintainers can use `--index` to check staged files; ancestry is checked after the merge commit exists. The complete [machine-readable map](CONTENT_PRESERVATION.json) records every source/destination pair.

This audit proves file-content preservation. It does not prove the separate renderers interoperate or that every runtime dependency and external art asset is supplied. See [integration status](INTEGRATION_STATUS.md) and [current checks](SUBMISSION_CHECKS.md).
