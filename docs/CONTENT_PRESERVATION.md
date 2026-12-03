# Content preservation

The collection preserves all file content from these captured source heads: `main`, `codex/character-studio`, `math-video-manim`, `math-video-generation`, and `science-video`. Exact commit IDs are in [source-branches.json](source-branches.json).

## Method

- Original source branches remain intact. Their commits are retained as ancestors through actual Git merges.
- All 9,324 file entries across the five source snapshots map to identical Git blobs and original file modes. This count includes shared files repeated across branches; it is not a count of unique files.
- Photo-reader, Character Studio and Manim implementation source trees stay at their existing paths with unchanged source bytes.
- The themed math branch's nine root Python files move into `math-video/math_video/`, its requirements into `math-video/`, and the original Toby JSON into `math-video/examples/`. The asset-loading files were subsequently adapted as described below; their exact original bytes remain archived.
- All five original root READMEs are retained verbatim under [source-readmes](source-readmes/). A new root overview and corrected math guide organize the submission without discarding the original wording.
- One older `age-adherence/src/guardian_eval.py` from the themed math branch differs from the newer main version. Its exact old blob is retained at `docs/source-snapshots/math-video-generation/age-adherence/src/guardian_eval.py`; the current photo-reader version remains active.
- The team authorized making the missing image pack optional. The active themed math asset loader/renderer and science asset loader/renderer/CLI now support built-in Pillow artwork. Their original source blobs and the original science module README are retained under `docs/source-snapshots/`, with every path recorded in the audit. Seven teaching, storyboard, audio and encoding files remain unchanged; see [artwork checks](ASSET_FREE_THEMES.md). New helper artwork modules are additions, not replacements for the archived originals.
- The final review applies an in-range browser installation dependency patch in `character-studio/web_site/package-lock.json`. Its exact original blob is retained under `docs/source-snapshots/character-studio/character-studio/web_site/package-lock.json`. Character Studio application source and its original package manifest remain unchanged. [Patch and verification scope](FINAL_REVIEW.md).
- Supplemental math/science videos are copied unchanged from previously extracted original presentation payloads, with their [provenance](../demos/provenance.json). Existing module videos are preserved and linked in place.

The final branch check also captured Yicong’s newer science commit `ee664a9`. Its original root `science_videos.zip` is mapped unchanged to `science-video/science_videos.zip`; the preceding science source commit remains in history. [Video catalog](../science-video/VIDEO_CATALOG.md).

## Recheck

From the repository root, with a normal Git clone containing merge history:

```sh
python3 scripts/verify_preservation.py
```

The verifier compares every recorded source tree entry, destination blob and file mode, and confirms source commit ancestry. Before a commit, maintainers can use `--index` to check staged files; ancestry is checked after the merge commit exists. The complete [machine-readable map](CONTENT_PRESERVATION.json) records every source/destination pair.

This audit proves preservation of the captured source content, including exact archived originals where active files were intentionally adapted. It does not prove the separate renderers interoperate. The old theme pack is now optional; model weights and credentials remain separate setup concerns. See [remaining connections](INTEGRATION_STATUS.md) and [current checks](SUBMISSION_CHECKS.md).
