# Integration status

This main-branch submission brings the team's source and demonstrations into an organized repository. The five module folders remain independent implementations. A complete photo → checked storyboard → selected character → math/science video workflow has not been connected or verified across the team modules.

## Contribution matrix

| Owner | Folder | Included implementation and evidence | Integration status |
| --- | --- | --- | --- |
| Shengbo Qian | [`age-adherence/`](../age-adherence/README.md) | Photo/explanation checks, age-adaptive prompting, storyboard contract, saved examples, and evaluation results. | Produces its own storyboard response. No complete adapter into the collected character or video modules. Cloud deployment and live model calls were not freshly verified for this consolidation. |
| Ryan Zhang | [`character-studio/`](../character-studio/README.md) | Editable characters, drawing/import, browser-local Qwen and Swin workflows, local diffusion source, portable packages, recorded demos, and prior verification report. | Character selection connects to Ryan's own bounded browser lesson engine. Shengbo's response and the separate team renderers are not connected automatically. |
| Kassym | [`math-video-manim/`](../math-video-manim/README.md) | Lesson JSON validation, ManimGL 2D/3D source, API/CLI, tests, and sample videos. | Accepts its own `LessonSpec`; no shared team storyboard or Character Studio importer is established. A fresh narrated render and 207 fast tests now pass; team handoff is still separate. See [verification](../math-video-manim/VERIFICATION.md). |
| Yicong | [`math-video/`](../math-video/README.md), [`science-video/`](../science-video/README.md) | Native arithmetic plans, legacy storyboard importer, themed rendering source, and a 31-topic science catalog. Math source is organized as `math-video/math_video/`. | Built-in drawings now make original image packs optional; fresh math/science renders pass without PNGs. The age-adherence visual schema is not handled by the legacy math importer. |

## Confirmed storyboard mismatch

The following formats are different:

| Producer or consumer | Relevant structure |
| --- | --- |
| Age-adherence response | `video_storyboard`, with `format_version: "1.0"` and `scenes[].visual.objects/equation/actions`. |
| Themed math native plan | `schema_version: "1.0"`, arithmetic metadata, scene-level objects/actions, poses, and checked durations. |
| Themed math legacy importer | Scene-level `visuals` or `objects`, optional equations, and a limited action list. |
| ManimGL renderer | `LessonSpec` facts and steps with its own validated action vocabulary. |
| Character Studio | Internal reviewed lesson specification and frozen action/narration timeline. |

In [`math_video/storyboard.py`](../math-video/math_video/storyboard.py), `normalize()` reads `visuals` (plural), never `visual` (singular). Passing Shengbo's inner storyboard therefore preserves narration but silently drops the nested visual payload. The existing renderer can proceed without executing the intended objects and actions. It must not be presented as successful visual integration.

The outer service response also needs deliberate extraction and error handling. An adapter must reject unresolved `video_storyboard_problems`, preserve stable object identities/counts, map supported actions and layouts, and reject unsupported concepts. Merely changing `visual` to `visuals` does not supply that behavior. The legacy render preparation also uses reveal scenes rather than reproducing the full upstream action semantics.

The saved native [`toby_dimes.json`](../math-video/examples/toby_dimes.json) exercises Yicong's own plan format. It is distinct from Shengbo's [hand-checked](../age-adherence/examples/toby_storyboard.json) and [live-recorded](../age-adherence/examples/toby_live_storyboard.json) Toby storyboards. A shared character name does not establish schema compatibility or identical lesson content.

## Built-in artwork and optional image packs

The original 20 theme images were not recovered. Default math and science renders now generate new deterministic background and mascot drawings from code. Original PNGs remain optional overrides; explicit packs retain strict validation. Both fresh 30-second examples rendered with zero external theme files. Teaching, storyboard, narration and encoding logic are unchanged. [Tests and source hashes](ASSET_FREE_THEMES.md).

Science's default optional art directory is resolved to the sibling `math-video/assets/math_video/` from its source location. No manual asset path is needed for the default built-in render. [Setup](SETUP.md).

## Character and timing adapters still required

- Validate the versioned `.character.zip`, retain the selected PNG/hash, and bind that snapshot to a reviewed lesson.
- Map the approved artwork to each renderer's coordinates, scales, poses, and supported actions. Whole-artwork characters do not automatically become a multi-pose rig.
- Reconcile scene durations, narration backends, subtitles, seeking, and export. Each module currently owns its timing rules.
- Define a versioned handoff and a supported lesson subset; preserve arithmetic object identities and values through every mapped action.
- Add an actual cross-module example with expected objects/actions, then verify the rendered result and rejected unsupported inputs.

These are remaining integration tasks, not features claimed by this submission.

## What the evidence establishes

Source inclusion, a recorded demo, an offline validation check, a new render, and a live cloud/model call are separate claims. [Submission checks](SUBMISSION_CHECKS.md) record the consolidation checks and their limits. Historical results remain attributed to their module and source snapshot.

[The demo index](../demos/README.md) links the included recordings without treating them as an integrated team demo. Character Studio's 42-second workflow is condensed presentation footage; separate lesson playback is included. Its [verification report](../character-studio/SUBMISSION_CHECK.json) describes offline tests and previously recorded local inference evidence, not fresh model inference during packaging.

There is no universal installation, shared authentication flow, common job queue, or verified complete pipeline in this collected submission. Use [the module-specific setup guide](SETUP.md) and each module's README for its own runtime.
