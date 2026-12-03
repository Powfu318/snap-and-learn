# Checks performed during team collection

Organization date: **2026-12-02**. These checks establish source preservation, corrected packaging, inspectable demos and limited offline behavior. They do not establish a running whole-team pipeline.

| Check | Result | Scope |
| --- | --- | --- |
| Source snapshots | All 9,323 entries across five heads retain identical blobs and file modes. | Includes shared entries repeated across branches; originals, mapped package paths, archived READMEs and one older file variant. [Audit](CONTENT_PRESERVATION.json). |
| Python syntax | 103 implementation files parsed without syntax errors. | Photo source, characters/local lessons, Manim package, themed math and science. No runtime/model compatibility claim. |
| Themed math package | CLI help passes; Toby strict validation matches `plan_toby()`. | Confirms corrected package placement and example path, without image assets or a render. |
| Themed math modes | Nine plans pass checks for teaching, verification and correction, including carrying/borrowing/negative results. | These are planner checks, not claims about K–2 suitability or narrated image output. |
| Science catalog | 31 topics list; 93 plans build across three response modes. | Structure/build behavior only; not expert content review. |
| Science script export | All 31 JSON storyboards and 31 narration files export and match expected plans. | Temporary output removed; no MP4, image asset, online voice or renderer test. |
| Saved photo storyboards | Two direct examples and the response's extracted `video_storyboard` validate. | The outer response envelope is not a storyboard. The original CLI exits 0 even when it reports structural issues; the check inspected actual validation problems. |
| Manim test readiness | Selected tests not run: `pytest` and `manimlib` are absent in the available environment. | Pydantic is available. This is a missing-dependency boundary, not evidence of a source logic failure. [Report](CURRENT_MANIM_CHECKS.json). |
| Demo payloads | Source hashes retained; two supplemental original animations added, four existing Manim payloads match presentation videos. | [Provenance](../demos/provenance.json). Existing Character Studio source/provenance remains intact. |
| Active team links | Team entry/setup/status/demo/preservation links checked against the collected tree. | Archived original documents retain their original relative links and wording. |

[Detailed offline module checks](CURRENT_MODULE_CHECKS.json) include commands, verification code, outputs, the corrected tuple/list check, and the expected rejection of the response wrapper.

## Previously recorded Character Studio checks

The unchanged character subtree retains its [submission report](../character-studio/SUBMISSION_CHECK.json): 165 browser tests, a broader Python run with 264 passes and 6 optional skips, and a targeted cartoon run with 20 passes. These runs overlap and must not be added into a unique-test total. Cartoon checks cover two tests skipped in the broader environment; four optional neural-voice checks remain outside those runs. The report records a transitive Node dependency advisory.

The actual local cartoon example and timing are prior development evidence, not fresh inference during this organization pass. [Demo limits](../character-studio/demo/README.md).

## Not run or supplied

- Fresh LLM/image inference, cloud/API access, online narration or paid services.
- New Manim renders or a full new themed math/science video.
- The 20 external themed background/pose images, model weights or cloud credentials.
- Shared reader-to-renderer or character-to-team-renderer adapters.
- One photo and one approved custom character passing through a unified app to a checked final video.
- Teacher/child usability or learning-outcome evaluation.

Follow [integration status](INTEGRATION_STATUS.md) for the remaining acceptance conditions. Do not promote an existing recorded demo, a clean JSON parse, or source co-location into a claim of whole-team integration.
