# Snap & Learn

**Helping children understand difficult ideas through checked explanations, personal characters, and visual stories.**

UChicago MS in Applied Data Science capstone · Shengbo Qian, Ryan Zhang, Kassymzhan Assimov, and Yicong Li.

When a child gets stuck on a worksheet, a caregiver may need a clearer way to explain the idea. Snap & Learn explores four complementary contributions to K–2 learning: understanding the question, creating a learning buddy, making mathematics visible, and bringing science concepts to life.

[Watch the demos](demos/README.md) · [Presentation evidence](docs/PRESENTATION_ALIGNMENT.md) · [Two-minute written walkthrough](docs/TWO_MINUTE_WALKTHROUGH.md) · [Set up a component](docs/SETUP.md) · [Technical architecture](docs/ARCHITECTURE.md)

## Why we chose this problem

We want to make early practice more understandable and give children a role in shaping the explanation. National results provide context: **24% of U.S. fourth-graders scored below NAEP Basic in mathematics in 2024**. [Official NAEP results](https://www.nationsreportcard.gov/reports/mathematics/2024/g4_8/).

These are grade-four results, not a K–2 estimate or evidence of our product’s impact. They motivate our interest in earlier support; our solution focuses on checked explanations, a child’s chosen character, and visible actions that illustrate the idea. [Source notes for the presentation’s additional figures and studies](docs/PRESENTATION_SOURCES.md).

## The four parts

| Part | The question we address | What distinguishes the implementation | Contributors |
| --- | --- | --- | --- |
| **1. Understand the worksheet** | What is the page asking, and what level of explanation fits? | Photo intake and grade inference connect to explanation checks, clarification decisions and structured storyboards with validation findings. | Shengbo Qian |
| **2. Create a learning buddy** | Who would the child like to learn with? | Build, draw or describe a buddy; keep the original and choose the final version. The selected character carries, shares and counts objects in Studio’s own lessons. | Ryan Zhang |
| **3. Make math visible** | How can children see what a calculation means? | Two complementary approaches: validated 2D/3D lesson specifications with timed narration, and themed lessons with explicit feedback modes for supported inputs. | Kassymzhan Assimov and Yicong Li |
| **4. Explore science through stories** | How can a concept become something children can observe and discuss? | 31 topics indexed by science and engineering standard codes, with authored diagrams, teaching/feedback branches and inspectable scripts and storyboards. | Yicong Li |

These are **implemented engineering differentiators**. Longer-term defensibility would need to be earned through broader tested coverage, reviewed content and a reliable shared experience. [Rationale, evidence and future defensibility](docs/PROJECT_RATIONALE.md).

## Part 1: Understand the worksheet

**Shengbo Qian · `Powfu318`**

Shengbo’s component starts with a worksheet photo. It checks image quality, estimates the grade level, and checks the mathematics and reading level of its explanation. It can ask a caregiver to clarify the question, request a clearer photo, or decline unsuitable material. A structured storyboard records the objects, equations and intended actions for a visual lesson.

- **Code and experiments:** [`age-adherence/`](age-adherence/).
- **Technical guide:** [Photo, explanation and storyboard service](age-adherence/README.md).
- **Example:** [Saved live response](age-adherence/examples/toby_live_response.json) and [checked storyboard](age-adherence/examples/toby_live_storyboard.json).

The saved examples document a service response and its checked storyboard. The school-hosted Cloud Run service requires separate sign-in; its source and recorded evaluation results are included here.

## Part 2: Create a learning buddy

**Ryan Zhang · `zryan0201`**

Children can assemble editable character parts, draw or import their own artwork, or describe an idea to a local language model. Optional AI tools refine details or develop a rough sketch into a cartoon version. The original stays available, and the child chooses what to keep.

In Character Studio’s own browser lessons, the selected buddy takes part in the explanation by carrying, sharing, counting and exploring objects. Characters assembled from parts use defined joints; drawings and AI cartoons move as complete images.

- **Code and setup:** [`character-studio/`](character-studio/README.md).
- **Try it:** [Public browser studio](https://my-lesson-buddy-studio.leftcloak4.chatgpt.site). The full diffusion makeover runs through a separately started local service.
- **Watch:** [42-second drawing and AI demo](character-studio/demo/Character_Drawing_AI_Demo_42s.mp4), [silent version](character-studio/demo/Character_Drawing_AI_Demo_42s_Silent.mp4), and [a completed lesson with an AI buddy](character-studio/demo/lesson-with-ai-buddy.mp4).
- **Rough-sketch example:** [Before and after](character-studio/demo/latest-rough-sketch/before_after.png), with the [original drawing, portable character and service evidence](character-studio/demo/latest-rough-sketch/).

The recorded workflow condenses drawing and processing time and predates the later rough-sketch selector. [Demo details](character-studio/demo/README.md).

## Part 3: Make math visible

**Kassymzhan Assimov · `kasimjan` · Yicong Li · `yicongli722`**

Kassymzhan and Yicong make mathematics visible in two complementary ways. Each engine uses its own lesson format:

| Approach | Contribution | Code and examples |
| --- | --- | --- |
| **Programmatic 2D/3D lessons** · Kassymzhan | Validated JSON lesson specifications, Manim scenes, narrated counting and actions, synchronized subtitles, an API, a command-line interface and tests. | [Manim guide](math-video-manim/README.md) · [3D addition](math-video-manim/output/add_3_2_3d_voiced.mp4) · [Make ten: 7 + 5](math-video-manim/kids-math-showtime/output/math_7_plus_5.mp4) |
| **Themed teaching and feedback** · Yicong | Short lessons with animal and background choices, plus different explanations for introducing an idea, confirming a correct answer or correcting a mistake. | [Themed math guide](math-video/README.md) · [Exact-count example storyboard](math-video/examples/toby_dimes.json) |

A [narrated Manim verification example](demos/verification/fresh_manim_3_plus_2.mp4) and [207 passing fast-test results](math-video-manim/VERIFICATION.md) document the checked rendering environment.

Kassymzhan’s contribution also preserves [Showtime scenes and Kokoro timing examples](math-video-manim/SHOWTIME_EVIDENCE.md), with scene code, narration, word timings and rendered videos. These examples use a separate external runtime; their setup and saved QA results are distinct from the verified core CLI.

Additional recorded examples include [2D addition](demos/videos/math_2d_3_plus_2.mp4), [Mia's apples](math-video-manim/output/mia_apples_showtime-v2.mp4), and [pizza halves and fourths](math-video-manim/showtime-out/pizza-halves-20261102-183627/final.mp4).

The themed renderer includes built-in backgrounds and animal poses, so it runs without a separate image pack. Optional PNG packs can replace those illustrations. [Math example using built-in artwork](demos/verification/fresh_themed_math.mp4) · [Verification and logic-preservation checks](docs/ASSET_FREE_THEMES.md).

## Part 4: Explore science through stories

**Yicong Li · `yicongli722`**

Yicong’s science catalog extends visual explanation beyond arithmetic, with 31 topics for kindergarten, Grades 1–2 and shared engineering activities. Diagrams, animated examples, questions and feedback are designed to help children observe and discuss each idea.

In the texture-sorting lesson, moving cards group rough and smooth samples. Lessons are selected from the catalog; automatic selection from a worksheet remains future work.

- **Code and catalog:** [`science-video/`](science-video/).
- **Setup:** [Setup and artwork instructions](science-video/TEAM_STATUS.md) and the [module guide](science-video/README.md).
- **Watch:** [Original 30-second texture-sorting animation](demos/videos/science_texture_sorting.mp4).
- **Complete recorded catalog:** [31 lesson videos with scripts and storyboards](science-video/VIDEO_CATALOG.md), preserved from Yicong’s science contribution.

Science rendering also supports the built-in themes. A [verified science example](demos/verification/fresh_science_texture.mp4) demonstrates rendering without external images. Scripts and storyboards can also be exported without rendering a video.

## Explore the repository

```text
age-adherence/      Worksheet understanding and checked storyboards
character-studio/   Personalized characters and their browser lesson experience
math-video-manim/   Programmatic 2D/3D math animation
math-video/         Themed math teaching and feedback
science-video/      K–2 science lessons
demos/              Team demonstration guide and original video assets
docs/               Setup, architecture, checks and source preservation
```

```sh
git clone https://github.com/snap-and-learn-team/snap-and-learn.git
cd snap-and-learn
```

Each component has its own runtime and setup instructions. Start with the [setup guide](docs/SETUP.md) to run a component, or the [demo guide](demos/README.md) to review saved outputs. Download an MP4 if GitHub does not play it inline.

Technical readers can inspect [architecture](docs/ARCHITECTURE.md), [verification summary](docs/SUBMISSION_CHECKS.md), the [final submission review](docs/FINAL_REVIEW.md), and the component-specific results. Each result is attributed to the component and verification scope it supports.

Original contributor branches and histories remain. [Original overview documents](docs/source-readmes/) and a [file-by-file preservation audit](docs/CONTENT_PRESERVATION.md) retain the source contributions. Retain each component’s data and model terms and [Character Studio notices](character-studio/THIRD_PARTY_NOTICES.md); public source visibility does not relicense third-party material.

## Future direction

The next step is to connect these contributions into one shared journey: photograph a worksheet, check the explanation, choose a learning buddy, and explore the idea through an animated lesson. This connection remains future work beyond the current capstone timeline.

We would first verify one complete photo-to-video journey, then expand the supported topics and evaluate safety, usability and learning outcomes with children, caregivers and teachers. The goal is a learning experience shaped by children’s own characters and stories, with a trusted grown-up involved throughout.
