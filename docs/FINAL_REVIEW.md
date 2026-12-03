# Final submission review

Reviewed **December 2, 2026**. The repository presents four complementary capstone components, with clear contributor ownership, component setup guides, recorded examples and a defined next phase. The checks below support that submission scope; they do not establish a fully connected product or learning-outcome results.

## Source preservation and setup

- All **9,324 source entries across five captured contributor heads** retain their original Git blobs and file modes, either active or archived. The original branch histories remain ancestors. [Audit and recheck command](CONTENT_PRESERVATION.md).
- **105 implementation Python files** parse without syntax errors. This is a syntax check, not a claim that every model or platform was exercised.
- The active team entry/setup/demo/review documents have no missing relative-link targets. Setup invocations were checked against the actual package scripts, command-line parsers and service entry points.
- The clone command now uses the canonical [team repository](https://github.com/snap-and-learn-team/snap-and-learn). The repository and [public browser Studio](https://my-lesson-buddy-studio.leftcloak4.chatgpt.site/) both returned HTTP 200 to anonymous requests. This checks page availability; it does not test live AI inference. The larger diffusion makeover still requires the separately started local service. [Page checks](verification/final-public-links.json).
- The earlier planner-only report now identifies its historical context and links to the later artwork/render evidence. Its original recorded results and limitations remain visible.

## Demonstrations and test evidence

| Area | Final review result | Evidence |
| --- | --- | --- |
| Team demos | All **12 MP4s directly linked from the demo guide** fully decode; six provenance entries match their source hashes/byte counts. Durations, sidecars and linked frame images check out. Five videos added during consolidation were visually sampled, with no presenter recordings visible in the sampled frames. | [Demo guide](../demos/README.md) · [media review](verification/final-media-review.json) |
| Latest science archive | The final branch check found and included Yicong’s newer contribution: **31 narrated 30-second videos**, 31 scripts and 31 storyboards. All videos fully decode; archive CRC, topic completeness and 155 scenes pass consistency checks. The archive is unchanged. | [Topic catalog](../science-video/VIDEO_CATALOG.md) · [archive verification](verification/science-archive-final-review.json) · [sampled frames](verification/science-archive-samples.png) |
| Character Studio browser | After a clean dependency install, the build succeeds, verifies **317 narration assets**, and all **165 browser tests pass** with no skips. | [Build/test report](verification/browser/final-browser-checks.json) · [test log](verification/browser/final-tests.log) |
| Character Studio Python | Earlier recorded evidence covers **266 distinct tests passing across two environments**, with four optional real neural-voice checks unverified. These Python tests were not rerun for a browser lockfile patch. | [Original submission report](../character-studio/SUBMISSION_CHECK.json) |
| Manim | Recorded renderer verification shows **207 passing fast tests**, with two slow render tests deselected, plus a separate **24.8-second narrated 1080p example**. Reported video/subtitle hashes match the current files. | [Verified environment and example](../math-video-manim/VERIFICATION.md) |
| Themed math/science | **11 artwork regression tests** pass in the recorded verification; seven teaching, storyboard, audio and encoding source hashes remain unchanged. Both verification examples render for **30 seconds** without external theme files. | [Artwork and render evidence](ASSET_FREE_THEMES.md) |

## Compatible dependency patch

The final review updates the browser lockfile's transitive `tar` dependency from **7.5.22 to 7.5.24**, within the existing `^7.0.1` dependency range. Only its version, download URL and integrity checksum changed. Application code and `package.json` are unchanged; the original lockfile remains in the preservation archive.

The patch resolves [one upstream advisory](https://github.com/isaacs/node-tar/security/advisories/GHSA-ph3c-p786-j4rp). The current audit still reports **one high-severity vulnerable installation package**, with 19 underlying advisory entries. Clearing that set requires a separately tested upgrade outside the pinned dependency range, including fixes at [tar 8.0.2 or later](https://github.com/isaacs/node-tar/security/advisories/GHSA-7c32-79xj-j3jp). This is **not a clean dependency audit**. [Recorded audit](verification/browser/final-dependency-audit.json).

## What remains future work

The next implementation phase is to connect the photo reader, selected character package and team renderers through shared adapters, then verify one complete journey through a common app. Cloud model calls, fresh local image-model inference and a classroom learning study were outside this final review. Existing saved AI outputs remain labelled as prior development evidence. The reader’s critic-output handling also needs hardening before stronger acceptance guarantees are appropriate; the [project rationale](PROJECT_RATIONALE.md) records the current limits and evidence behind each contribution.

For judges, use the [two-minute written walkthrough](TWO_MINUTE_WALKTHROUGH.md) to present the four contributions, show the linked demonstrations, and close with the shared experience the team plans to build next.

## Presentation support

The current 16-slide Drive presentation was compared read-only with the repository. Its character, core math and science demonstrations have source or saved-output support. [The evidence map](PRESENTATION_ALIGNMENT.md) links the slide groups to that support and distinguishes the intended shared workflow, preserved Showtime extensions and current core verification. [Primary-source notes](PRESENTATION_SOURCES.md) define the motivation figures and study populations.

The reader’s clean-page, clarification, refusal and grade-matching counts were independently recounted from retained CSV rows. The 87-input aggregate remains attributed to the contributor’s summary: 82 complete case rows are retained, with five further cases recorded only as a comment. [Retained-row audit](verification/presentation-reader-evidence.json). No presentation or original evaluation file was changed.
