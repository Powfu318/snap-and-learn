# Technical architecture

Snap & Learn brings four complementary contributions into one capstone repository: worksheet understanding, personalized characters, visual mathematics and science lessons. These contributions are implemented across five module folders because mathematics has two rendering approaches. Each component has its own runtime and input format; connecting them into one shared application is the next phase.

## Ownership and responsibilities

| Owner | Module folder | Responsibility |
| --- | --- | --- |
| Shengbo Qian | [`age-adherence/`](../age-adherence/README.md) | Photo checks, age-adaptive explanations, storyboard generation, and evaluation. |
| Ryan Zhang | [`character-studio/`](../character-studio/README.md) | Character creation and selection, local AI artwork workflows, portable character packages, and a separate browser lesson engine. |
| Kassymzhan Assimov | [`math-video-manim/`](../math-video-manim/README.md) | Validated lesson JSON, ManimGL 2D/3D scenes, narration, subtitles, and video rendering. |
| Yicong Li | [`math-video/`](../math-video/README.md), [`science-video/`](../science-video/README.md) | Themed arithmetic videos and a 31-topic K–2 science catalog with scripts, diagrams, and video rendering. |

## Implemented paths within each module

The diagram shows the implemented flow within each component. Each path uses its own documented runtime, dependencies and lesson contract. Connections between components remain future work.

```mermaid
flowchart TB
  subgraph A[Shengbo: age-adherence]
    A1[Photo and learner age] --> A2[Photo and explanation checks]
    A2 --> A3[Storyboard response and validation findings]
  end
  subgraph B[Ryan: character-studio]
    B1[Build, draw, describe, or import] --> B2[Explicit character selection]
    B2 --> B3[Portable character package]
    B2 --> B4[Reviewed lesson in own browser engine]
    B4 --> B5[Checked timeline and video export]
  end
  subgraph C[Kassym: math-video-manim]
    C1[Template or LessonSpec JSON] --> C2[Math and age validation]
    C2 --> C3[ManimGL 2D or supported 3D scene]
    C3 --> C4[Narration, subtitles, and MP4]
  end
  subgraph D[Yicong: math-video]
    D1[Arithmetic, native plan, or legacy storyboard] --> D2[Themed math renderer]
    D3[Built-in drawings or optional PNG art] --> D2
    D2 --> D4[Timed storyboard and MP4]
  end
  subgraph E[Yicong: science-video]
    E1[Topic and response mode] --> E2[Science script and diagram scenes]
    E2 --> E3[Draft JSON and narration text]
    E2 --> E4[Themed science renderer]
    E5[Built-in drawings or optional PNG art] --> E4
    E4 --> E6[Timed storyboard and MP4]
  end
```

## Data and rendering contracts

**Age-adherence storyboard.** The service's `video_storyboard` uses `format_version: "1.0"` and `scenes[].visual`, containing objects, equations, goals, and actions. Its validator checks counts, arithmetic, narration numbers, and action references. Consumers must also inspect `video_storyboard_problems`. See [the source contract](../age-adherence/STORYBOARD_FORMAT.md).

**Character package.** Character Studio's exchange format is a `.character.zip` with a version-1 manifest and a 600 × 800 RGBA `character.png`; the manifest hashes the exact PNG bytes. Builder characters can retain compatible parts and authored joints. Drawing and cartoon characters move as whole artwork. This format is implemented in Character Studio; the other renderers do not import it automatically. See [the team handoff](../character-studio/TEAM_HANDOFF.md).

**Manim lesson.** Kassymzhan’s `LessonSpec` contains topic, grade, difficulty, mathematical facts, and steps with a fixed action vocabulary. Validation precedes rendering. Its JSON format is different from Shengbo's storyboard and Ryan's internal browser lesson specification. 3D support covers a subset of the 2D topics. See [the module guide](../math-video-manim/README.md).

**Showtime examples.** The math contribution also preserves Python scenes, narration, word-timestamp files and rendered story examples. Their external `st_manim` runtime is not included in the verified core installation. The core JSON path uses a fixed action vocabulary; Showtime scene Python has a separate execution boundary. Voice and QA evidence differ by path. See [Showtime evidence and requirements](../math-video-manim/SHOWTIME_EVIDENCE.md).

**Themed math plan.** Yicong's native plan uses `schema_version: "1.0"`, arithmetic operands, scene objects/actions, character poses, and initial scene durations totaling 30 seconds. A separate legacy normalizer accepts broader scene JSON. Neither path constitutes a complete adapter from the age-adherence format.

**Science lesson.** The topic catalog builds its own scene data for diagram-based teaching and feedback. Script-only export can operate without theme images. Video rendering uses built-in drawings or optional PNG overrides, FFmpeg/FFprobe, and a selected narration backend.

## Contracts for the shared workflow

The photo reader uses singular `visual`; the themed math legacy importer reads plural `visuals` or scene-level `objects`. The importer silently ignores `visual`, so narration may parse while the intended objects, equations and actions are lost. A shared adapter must map action meanings, layouts, timing and object identities, then validate the result. A key rename alone cannot establish that compatibility.

Character Studio's reviewed lesson specification is independent of both team math formats. Reusing its approved PNG in a team renderer requires package validation, a frozen selected version, sizing and coordinate mapping, and a supported animation contract. It does not supply automatic limbs or theme-specific character poses.

## Artwork and runtime dependencies

The themed math and science renderers support four theme families. New code-drawn defaults make the 20 original PNGs optional; explicit custom packs remain validated. Science now resolves the optional sibling art folder from its source location. This artwork fallback does not add a reader or personalized-character adapter. See [shared workflow contracts](INTEGRATION_STATUS.md) and [setup](SETUP.md).

## Execution and evidence

The components use separate Python/browser environments, output conventions, and narration backends. A cloud reader, local diffusion service, browser model worker, and Manim renderer are different runtimes. Their services and dependencies must be configured individually until shared deployment and orchestration are implemented.

[`demos/`](../demos/README.md) indexes recorded evidence. [Submission checks](SUBMISSION_CHECKS.md) distinguish checks run during consolidation from historical records such as [Character Studio's verification report](../character-studio/SUBMISSION_CHECK.json). Cloud calls and a complete shared workflow were outside those checks.

Original branch README snapshots and source revisions are recorded under [`source-readmes/`](source-readmes/) and [`source-branches.json`](source-branches.json). Historical branch names and setup assumptions in preserved documentation describe those source snapshots.
