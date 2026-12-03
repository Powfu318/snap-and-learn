# Snap & Learn

**From a worksheet photo to a checked explanation, with a learning buddy a child can create.**

UChicago MS in Applied Data Science capstone · Shengbo Qian, Ryan Zhang, Kassymzhan Assimov, and Yicong Li.

Snap & Learn explores caregiver-supported K–2 practice: understand the page, check the explanation, and make its ideas visible through short lessons and personalized characters.

**This main branch collects the team's independently developed modules. The complete photo → checked storyboard → personalized character → math/science video pipeline is not yet connected or verified.** Each module keeps its own setup and evidence.

[Demo guide](demos/README.md) · [Integration status](docs/INTEGRATION_STATUS.md) · [Architecture](docs/ARCHITECTURE.md) · [Run a module](docs/SETUP.md) · [Source preservation](docs/CONTENT_PRESERVATION.md)

## Team contributions

| Contributor | Module | Included work | Start here |
| --- | --- | --- | --- |
| **Shengbo Qian** · `Powfu318` | [Photo understanding and checked storyboards](age-adherence/) | Photo intake/quality, grade inference, age-adaptive explanations, math/readability checks, storyboard validation, service, experiments and results. | [Original guide](age-adherence/README.md) · [Saved live storyboard](age-adherence/examples/toby_live_storyboard.json) |
| **Ryan Zhang** · `zryan0201` | [Character Studio](character-studio/) | Builder/drawing, local text-to-parts AI, detail restoration, sketch-to-cartoon generation, portable characters, and its own reviewed browser lesson engine. | [Feature guide](character-studio/README.md) · [42-second demo](character-studio/demo/Character_Drawing_AI_Demo_42s.mp4) · [Public browser studio](https://my-lesson-buddy-studio.leftcloak4.chatgpt.site) |
| **Kassymzhan Assimov** · `kasimjan` | [Manim math](math-video-manim/) | Validated JSON lesson specs, 2D/3D animation, narration/subtitles, API/CLI, tests and rendered examples. | [Original guide](math-video-manim/README.md) · [3D example](math-video-manim/output/add_3_2_3d_voiced.mp4) · [Make ten](math-video-manim/kids-math-showtime/output/math_7_plus_5.mp4) |
| **Yicong Li** · `yicongli722` | [Themed math](math-video/) and [science](science-video/) | Teaching/verification/correction math, themed rendering, exact-count storyboard input and 31 K–2 science topics. Theme artwork must still be supplied. | [Math guide](math-video/README.md) · [Science setup/status](science-video/TEAM_STATUS.md) · [Science demo](demos/videos/science_texture_sorting.mp4) |

The two math engines are complementary prototypes: **Manim** provides programmatic 2D/3D scenes; **themed math** provides short teaching/feedback videos with animal/background choices. Both retain separate requirements and input formats.

## Watch before installing

| Demonstration | What it establishes |
| --- | --- |
| [Draw → AI makeover → select](character-studio/demo/Character_Drawing_AI_Demo_42s.mp4) · [silent version](character-studio/demo/Character_Drawing_AI_Demo_42s_Silent.mp4) | Recorded local character workflow; drawing/processing time condensed. It predates the later rough-sketch selector. |
| [Latest rough-sketch comparison](character-studio/demo/latest-rough-sketch/before_after.png) | Actual saved drawing and accepted local-service proposal, with original, character package and evidence. |
| [Lesson starring an AI buddy](character-studio/demo/lesson-with-ai-buddy.mp4) | Completed output in Ryan's engine; raster artwork moves intact. |
| [Manim 3D addition](math-video-manim/output/add_3_2_3d_voiced.mp4) · [make ten](math-video-manim/kids-math-showtime/output/math_7_plus_5.mp4) | Existing standalone math-renderer outputs. |
| [Science texture sorting](demos/videos/science_texture_sorting.mp4) | Original 30-second science presentation animation; automatic topic recognition is not shown. |
| [Photo → checked storyboard artifact](age-adherence/examples/toby_live_storyboard.json) | Saved service output. The school Cloud Run service requires sign-in and was not rechecked during this collection. |

GitHub may require downloading an MP4 to play it. [Demo provenance and limits](demos/README.md). The public browser studio is Ryan's standalone prototype, with its own reader and teaching range; it is not a deployment of every teammate's backend.

## What is connected today

- Shengbo's lane has its own photo intake, explanation checking and storyboard service, with saved experiments.
- Ryan's lane connects character creation, reviewed questions, narrated actions and video export inside its browser engine. Full diffusion requires a separately started local service.
- Each video lane connects its own lesson planning/validation and rendering using that engine's schemas, timing and assets.

**Still outstanding:** reader-to-renderer adapters; personalized characters inside the Manim/themed/science engines; shared action/coordinate/narration contracts; a common app/job service; and a whole-team test using the same photo, approved character and final video. The original themed math/science artwork is absent from the source branches.

The reader's `visual` field is not the themed renderer's `visuals`/`objects` contract. A legacy parse can drop visual instructions, so successful parsing is not evidence of a working visual handoff. [Detailed status and acceptance checks](docs/INTEGRATION_STATUS.md).

## Run and review

```sh
git clone https://github.com/Powfu318/snap-and-learn.git
cd snap-and-learn
```

Choose one module from [the setup index](docs/SETUP.md). There is no universal installer or verified whole-team launch command yet. Keep environments separate; cloud access and local model downloads are explicit setup steps.

Original contributor branches and commit histories remain. [Source overview documents](docs/source-readmes/) are archived verbatim. A [blob-by-blob audit](docs/CONTENT_PRESERVATION.json) maps source files to their final locations. The themed math files were relocated into a valid package without editing their Python source bytes. No source branch is deleted or force-pushed.

## Evidence and boundaries

Module results are not a new whole-team evaluation. [Current collection checks](docs/SUBMISSION_CHECKS.md) distinguish checks run now, prior records, and prerequisites still missing.

This is a supervised capstone prototype. Adult review, content screening, visual fidelity, compatibility and learning outcomes need further evaluation. Retain lane-specific data/model/license notices: [reader data terms](docs/source-readmes/main.README.md#data-license), [Character Studio notices](character-studio/THIRD_PARTY_NOTICES.md), and the original documentation. Source publication does not relicense third-party data or model weights.

## Future direction

This capstone brings together the building blocks for a more personal learning experience: understanding a worksheet, checking an explanation, letting children create their own learning buddy, and turning ideas into animated lessons. Full integration extends beyond the current capstone timeline, but the work establishes a concrete foundation for the next phase.

The next phase would connect these modules through shared lesson and character contracts, first verify one complete photo-to-video journey, then expand supported topics and evaluate safety, usability, and learning outcomes with children, caregivers, and teachers. The integration work is an opportunity to turn the team's individual technical strengths into one coherent experience.

Our long-term vision is for children to encounter difficult ideas through characters they create and stories they can recognize as their own—with a trusted grown-up involved throughout the learning journey.
