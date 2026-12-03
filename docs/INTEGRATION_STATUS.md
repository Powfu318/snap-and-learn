# Integration status

This main-branch submission brings the team's source and demonstrations into an organized repository. The five module folders remain independent implementations. A complete photo → checked storyboard → selected character → math/science video workflow has not been connected or verified across the team modules.

## Contribution matrix

| Owner | Folder | Included implementation and evidence | Integration status |
| --- | --- | --- | --- |
| Shengbo Qian | [`age-adherence/`](../age-adherence/README.md) | Photo/explanation checks, age-adaptive prompting, storyboard contract, saved examples, and evaluation results. | Produces its own storyboard response. No complete adapter into the collected character or video modules. Cloud deployment and live model calls were not freshly verified for this consolidation. |
| Ryan Zhang | [`character-studio/`](../character-studio/README.md) | Editable characters, drawing/import, browser-local Qwen and Swin workflows, local diffusion source, portable packages, recorded demos, and prior verification report. | Character selection connects to Ryan's own bounded browser lesson engine. Shengbo's response and the separate team renderers are not connected automatically. |
| Kassym | [`math-video-manim/`](../math-video-manim/README.md) | Lesson JSON validation, ManimGL 2D/3D source, API/CLI, tests, and sample videos. | Accepts its own `LessonSpec`; no shared team storyboard or Character Studio importer is established. Included videos are recorded evidence, not a new full rendering run. |
| Yicong | [`math-video/`](../math-video/README.md), [`science-video/`](../science-video/README.md) | Native arithmetic plans, legacy storyboard importer, themed rendering source, and a 31-topic science catalog. Math source is organized as `math-video/math_video/`. | All 20 theme PNGs are missing. Science needs an explicit asset path in this layout. The age-adherence visual schema is not handled by the legacy math importer. |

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

## Missing theme artwork and path boundary

The captured branches contain none of these 20 required PNGs:

```text
math-video/assets/math_video/
  dino_space/      background.png idle.png thinking.png pointing.png celebrating.png
  rabbit_forest/   background.png idle.png thinking.png pointing.png celebrating.png
  dog_stadium/     background.png idle.png thinking.png pointing.png celebrating.png
  fox_ocean/       background.png idle.png thinking.png pointing.png celebrating.png
```

Full themed math/science video rendering requires the original artwork or an explicitly supplied compatible asset set. No replacement images were invented during collection. Science topic listing and script-only export do not need the artwork.

Science retains the original implicit default `../snap-and-learn-math-video/assets/math_video`. From `science-video/`, use `--asset-dir ../math-video/assets/math_video` after supplying the assets, or use its `--assets-zip` input. The explicit path resolves the collected layout; it does not resolve the missing files. See [setup](SETUP.md) and [science team status](../science-video/TEAM_STATUS.md).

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
