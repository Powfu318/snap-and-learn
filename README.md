# Snap & Learn

**Helping children understand difficult ideas through checked explanations, personal characters, and visual stories.**

UChicago MS in Applied Data Science capstone · Shengbo Qian, Ryan Zhang, Kassymzhan Assimov, and Yicong Li.

Our project explores a familiar moment in K–2 learning: a child has a worksheet but needs a clearer, more inviting way to understand it. We approach that challenge through four complementary product areas—understanding the question, creating a learning buddy, making mathematics visible, and bringing science concepts to life.

[Watch the demos](demos/README.md) · [Two-minute written walkthrough](docs/TWO_MINUTE_WALKTHROUGH.md) · [Run a part](docs/SETUP.md) · [Technical architecture](docs/ARCHITECTURE.md)

## The four parts

| Part | The question we address | What we built | Contributors |
| --- | --- | --- | --- |
| **1. Understand the worksheet** | What is the page asking, and what level of explanation fits? | Photo intake, grade inference, checked explanations and structured storyboards. | Shengbo Qian |
| **2. Create a learning buddy** | Who would the child like to learn with? | Editable character parts, drawing tools, local AI description and drawing makeover, and character-led lessons. | Ryan Zhang |
| **3. Make math visible** | How can children see what a calculation means? | Two approaches to narrated math animation: programmatic 2D/3D scenes and themed teaching/feedback videos. | Kassymzhan Assimov and Yicong Li |
| **4. Explore science through stories** | How can a concept become something children can observe and discuss? | A 31-topic K–2 catalog with animated examples, questions and feedback. | Yicong Li |

## Part 1: Understand the worksheet

**Shengbo Qian · `Powfu318`**

This part starts with a photograph of the learning material. It checks photo quality, infers the grade level, develops an age-appropriate explanation, and checks its mathematical and reading-level content. Its intake policy can ask a caregiver for clarification, request a clearer photo, or decline unsuitable material. A structured storyboard records the explanation's objects, equations and intended actions.

- **Code and experiments:** [`age-adherence/`](age-adherence/).
- **Technical guide:** [Photo, explanation and storyboard service](age-adherence/README.md).
- **Example:** [Saved live response](age-adherence/examples/toby_live_response.json) and [checked storyboard](age-adherence/examples/toby_live_storyboard.json).

The example is a saved service artifact. The school Cloud Run service uses separate sign-in; the repository includes its source and recorded research results.

## Part 2: Create a learning buddy

**Ryan Zhang · `zryan0201`**

Children can build a character from editable parts, draw or import their own artwork, or describe an idea to a local language model. Optional AI tools refine details or develop a rough drawing into a cartoon proposal. The original remains available, and the child chooses the version to keep.

Inside the included browser lesson engine, that chosen buddy carries, shares, counts and explores objects during a reviewed explanation. Parts characters use authored joints; drawings and AI cartoons move as whole artwork.

- **Code and setup:** [`character-studio/`](character-studio/README.md).
- **Try it:** [Public browser studio](https://my-lesson-buddy-studio.leftcloak4.chatgpt.site). The larger diffusion makeover runs in the separately started local studio.
- **Watch:** [42-second drawing and AI demo](character-studio/demo/Character_Drawing_AI_Demo_42s.mp4), [silent version](character-studio/demo/Character_Drawing_AI_Demo_42s_Silent.mp4), and [a completed lesson with an AI buddy](character-studio/demo/lesson-with-ai-buddy.mp4).
- **Latest update:** [Rough-sketch before/after](character-studio/demo/latest-rough-sketch/before_after.png), with [original, character package and service evidence](character-studio/demo/latest-rough-sketch/).

The recorded workflow condenses drawing and processing time and predates the later rough-sketch selector. [Demo details](character-studio/demo/README.md).

## Part 3: Make math visible

**Kassymzhan Assimov · `kasimjan` · Yicong Li · `yicongli722`**

This part turns quantities, operations and explanations into visible actions. We retain two complementary engines, each with its own strengths and input format:

| Approach | Contribution | Code and examples |
| --- | --- | --- |
| **Programmatic 2D/3D lessons** · Kassymzhan | Validated JSON lesson specifications, Manim scenes, narrated counting/actions, subtitle timing, API/CLI and tests. | [Manim guide](math-video-manim/README.md) · [3D addition](math-video-manim/output/add_3_2_3d_voiced.mp4) · [Make ten: 7 + 5](math-video-manim/kids-math-showtime/output/math_7_plus_5.mp4) |
| **Themed teaching and feedback** · Yicong | Short lessons with animal/background choices and different explanations for teaching, correct answers and corrections. | [Themed math guide](math-video/README.md) · [Exact-count example storyboard](math-video/examples/toby_dimes.json) |

A [fresh narrated Manim example](demos/verification/fresh_manim_3_plus_2.mp4) and [207 passing fast-test results](math-video-manim/VERIFICATION.md) are included for reproducibility.

Additional recorded examples include [2D addition](demos/videos/math_2d_3_plus_2.mp4), [Mia's apples](math-video-manim/output/mia_apples_showtime-v2.mp4), and [pizza halves and fourths](math-video-manim/showtime-out/pizza-halves-20261102-183627/final.mp4).

The themed renderer now includes built-in backgrounds and animal poses, so no external image pack is required. Optional PNG packs can override the drawings. [Fresh asset-free math render](demos/verification/fresh_themed_math.mp4) · [Verification and logic-preservation checks](docs/ASSET_FREE_THEMES.md).

## Part 4: Explore science through stories

**Yicong Li · `yicongli722`**

The science component expands visual explanation beyond arithmetic. Its catalog covers 31 topics across kindergarten, Grades 1–2 and shared engineering activities. Authored diagrams, animated examples, questions and response-specific feedback give children ways to inspect and discuss a concept.

The texture-sorting example, for instance, presents rough and smooth samples with moving sorting cards. The catalog selects lessons explicitly; automatic worksheet-topic selection is a future development step.

- **Code and catalog:** [`science-video/`](science-video/).
- **Setup:** [Current folder and artwork instructions](science-video/TEAM_STATUS.md) and [original module guide](science-video/README.md).
- **Watch:** [Original 30-second texture-sorting animation](demos/videos/science_texture_sorting.mp4).
- **Complete recorded catalog:** [31 lesson videos with scripts and storyboards](science-video/VIDEO_CATALOG.md), preserved from Yicong’s latest branch update.

Science rendering also works with the built-in themes. [Fresh asset-free science render](demos/verification/fresh_science_texture.mp4) is included alongside the original presentation example. Script-only catalog export remains available.

## Explore the repository

```text
age-adherence/       Worksheet understanding and checked storyboards
character-studio/   Personalized characters and their browser lesson experience
math-video-manim/   Programmatic 2D/3D math animation
math-video/         Themed math teaching and feedback
science-video/      K–2 science lessons
demos/              Team video guide and original demonstration assets
docs/               Setup, architecture, checks and source preservation
```

```sh
git clone https://github.com/snap-and-learn-team/snap-and-learn.git
cd snap-and-learn
```

Each part has its own runtime and setup instructions. Start with [the setup index](docs/SETUP.md) or [the demo guide](demos/README.md); GitHub may require downloading an MP4 to play it.

Technical readers can inspect [architecture](docs/ARCHITECTURE.md), [current collection checks](docs/SUBMISSION_CHECKS.md), the [final submission review](docs/FINAL_REVIEW.md), and the lane-specific results. Recorded module results are distinct from whole-project evaluation.

Original contributor branches and histories remain. [Original overview documents](docs/source-readmes/) and a [file-by-file preservation audit](docs/CONTENT_PRESERVATION.md) retain the source contributions. Keep the lane-specific data/model terms and [Character Studio notices](character-studio/THIRD_PARTY_NOTICES.md); public source visibility does not relicense third-party material.

## Future direction

This capstone brings together the building blocks for a more personal learning experience: understanding a worksheet, checking an explanation, letting children create their own learning buddy, and turning ideas into animated lessons. Full integration extends beyond the current capstone timeline, but the work establishes a concrete foundation for the next phase.

The next phase would connect these modules through shared lesson and character contracts, first verify one complete photo-to-video journey, then expand supported topics and evaluate safety, usability, and learning outcomes with children, caregivers, and teachers. The integration work is an opportunity to turn the team's individual technical strengths into one coherent experience.

Our long-term vision is for children to encounter difficult ideas through characters they create and stories they can recognize as their own—with a trusted grown-up involved throughout the learning journey.
