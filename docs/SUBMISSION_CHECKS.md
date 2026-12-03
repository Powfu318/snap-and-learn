# Checks performed during team collection

Organization date: **2026-12-02**. These checks establish source preservation, corrected packaging, inspectable demos and limited offline behavior. They do not establish a running whole-team pipeline.

[Final submission review](FINAL_REVIEW.md) records the later full demo check, anonymous page availability, browser dependency patch and fresh browser build/tests.

| Check | Result | Scope |
| --- | --- | --- |
| Source snapshots | All 9,324 entries across five captured heads retain identical blobs and file modes, either active or archived. | Includes shared entries repeated across branches, mapped package paths, original READMEs, one older file variant and originals of the authorized artwork-layer adaptations. [Audit](CONTENT_PRESERVATION.json). |
| Python syntax | 105 implementation files parsed without syntax errors. | Photo source, characters/local lessons, Manim package, themed math and science. No runtime/model compatibility claim. |
| Themed math package | CLI help passes; Toby strict validation matches `plan_toby()`. | Confirms corrected package placement and example path, without image assets or a render. |
| Themed math modes | Nine plans pass checks for teaching, verification and correction, including carrying/borrowing/negative results. | These are planner checks, not claims about K–2 suitability or narrated image output. |
| Science catalog | 31 topics list; 93 plans build across three response modes. | Structure/build behavior only; not expert content review. |
| Science script export | All 31 JSON storyboards and 31 narration files export and match expected plans. | Temporary output removed; no MP4, image asset, online voice or renderer test. |
| Saved photo storyboards | Two direct examples and the response's extracted `video_storyboard` validate. | The outer response envelope is not a storyboard. The original CLI exits 0 even when it reports structural issues; the check inspected actual validation problems. |
| Fresh Manim tests | **207 passed; 2 slow render tests deselected.** | Isolated macOS Apple Silicon / Python 3.12.13 / ManimGL 1.7.2 environment. Added a compatibility lock with `setuptools<81`; no teammate implementation or test assertions changed. [Report](CURRENT_MANIM_CHECKS.json) · [commands](../math-video-manim/VERIFICATION.md). |
| Fresh narrated Manim render | **3 + 2 = 5** renders at 1080p / 30 fps for 24.8 seconds. | Local Samantha narration; audio, subtitles, sampled quantities and full FFmpeg decode checked. This direct example is separate from the two deselected pytest render tests. [MP4](../demos/verification/fresh_manim_3_plus_2.mp4). |
| Built-in theme artwork | **11 regression tests passed**; no external image files needed. | Four themes/four poses; PNG override and ZIP validation retained. Seven teaching, storyboard, audio and encoding files have unchanged hashes. [Report](verification/theme_art/asset-free-verification.json). |
| Fresh themed math/science renders | Both examples render for **30 seconds at 960 × 540 / 18 fps**. | 21 + 35 and texture sorting; built-in artwork, silent audio, full FFmpeg decode and sampled-frame review. [Examples and commands](ASSET_FREE_THEMES.md). |
| Latest science archive | **31 narrated videos**, 31 scripts and 31 storyboards from the newer science branch are included unchanged. | All 31 MP4s fully decode; CRC and 155 scene/sidecar consistency checks pass. [Catalog](../science-video/VIDEO_CATALOG.md) · [verification](verification/science-archive-final-review.json). |
| Demo payloads | Source hashes retained; two supplemental original animations added, four existing Manim payloads match presentation videos. | [Provenance](../demos/provenance.json). Existing Character Studio source/provenance remains intact. |
| Active team links | Team entry/setup/status/demo/preservation links checked against the collected tree. | Archived original documents retain their original relative links and wording. |
| Final browser build and tests | Clean install/build and **165 browser tests passed** after the compatible `tar` lockfile patch; **317 narration assets** verified. | Runtime source unchanged. An upstream installation dependency warning remains documented; this is not a clean dependency audit. [Final review](FINAL_REVIEW.md). |

[Detailed offline module checks](CURRENT_MODULE_CHECKS.json) include commands, verification code, outputs, the corrected tuple/list check, and the expected rejection of the response wrapper.

## Presentation comparison

The [slide evidence map](PRESENTATION_ALIGNMENT.md) follows the current 16-slide Drive edition. The comparison was read-only. [Recorded reader figures and retained-row recount](verification/presentation-reader-evidence.json) separate directly recounted subgroups from the contributor’s 87-input aggregate; [source notes](PRESENTATION_SOURCES.md) qualify national statistics and published learning studies. Showtime and science answer-mode boundaries are documented in the corresponding component guides.

## Previously recorded Character Studio checks

The unchanged character subtree retains its [submission report](../character-studio/SUBMISSION_CHECK.json): 165 browser tests, a broader Python run with 264 passes and 6 optional skips, and a targeted cartoon run with 20 passes. These runs overlap and must not be added into a unique-test total. Cartoon checks cover two tests skipped in the broader environment; four optional neural-voice checks remain outside those runs. The report records a transitive Node dependency advisory.

The actual local cartoon example and timing are prior development evidence, not fresh inference during this organization pass. [Demo limits](../character-studio/demo/README.md).

## Not run or supplied

- Fresh LLM/image inference, cloud/API access, online narration or paid services.
- The two slow pytest Manim render tests; one fresh narrated example was checked separately.
- The original 20 themed background/pose images. They are now optional and replaced by built-in fallback artwork when absent.
- Model weights or cloud credentials.
- Shared reader-to-renderer or character-to-team-renderer adapters.
- One photo and one approved custom character passing through a unified app to a checked final video.
- Teacher/child usability or learning-outcome evaluation.

Follow [integration status](INTEGRATION_STATUS.md) for the remaining acceptance conditions. Do not promote an existing recorded demo, a clean JSON parse, or source co-location into a claim of whole-team integration.

## Presentation walkthrough

The [two-minute read-aloud walkthrough](TWO_MINUTE_WALKTHROUGH.md) presents the four product areas and closes with the future shared journey. It is a text artifact, not a new walkthrough video.
