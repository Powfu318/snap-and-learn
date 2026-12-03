# Project rationale and differentiation

Snap & Learn explores how families can make an early learning explanation clearer, more personal and more concrete. The solution is the focus: understand the question, let the child choose a learning buddy, and represent an idea through visible actions and narration. The current repository demonstrates four complementary contributions; connecting them into one shared experience remains future work.

## Why this problem

The 2024 U.S. NAEP mathematics assessment reports **24% of fourth-graders below NAEP Basic** and **39% at or above NAEP Proficient**. These nationally representative results provide context for our interest in foundational learning. [NCES/NAEP mathematics results](https://www.nationsreportcard.gov/reports/mathematics/2024/g4_8/).

The assessment took place in January–March 2024, with results released on January 29, 2025. It measures grade-four mathematics, rather than K–2 performance or demand for our product. NAEP Proficient also differs from state or district definitions of grade-level proficiency. [Official release](https://www.nagb.gov/news-and-events/news-releases/2025/nations-report-card-decline-in-reading-progress-in-math.html), [achievement-level explanation](https://www.nationsreportcard.gov/reports/mathematics/2024/g4_8/).

Our design response is to support explanation and guided early practice. We want children to follow what happens to the objects in a problem and choose a character they recognize as their own. Whether this improves engagement, caregiver experience or learning outcomes requires evaluation with families and teachers. National assessment results do not establish those benefits.

The presentation uses additional national figures and published video-learning research. Their populations, definitions and limitations are recorded in [presentation source notes](PRESENTATION_SOURCES.md); the [slide evidence map](PRESENTATION_ALIGNMENT.md) connects those claims to the implementation.

## What makes each contribution distinctive

### 1. Worksheet understanding — Shengbo Qian

The reader puts an explicit decision process around generation: assess the photo, estimate the grade, request clarification or a retake when indicated, and attempt repairs when checks flag problems. Its structured storyboard makes objects, equations and intended actions available for inspection. The engineering strength is the connection between interpretation, review findings and a possible visual explanation.

[Decision and repair policy](../age-adherence/src/guardian.py) · [storyboard checks](../age-adherence/src/storyboard.py) · [saved-example verification](CURRENT_MODULE_CHECKS.json).

**Current boundary:** Model confidence is an estimate, and the checks provide partial review. In the current implementation, an unparseable critic response defaults to an `ok` verdict; this layer needs hardening before it can support a fail-closed acceptance claim. The active guardian reports readability scores; critic verdicts and arithmetic checks trigger rewrites. We make no guarantee of correct interpretation or child-safe output.

### 2. Personalized characters — Ryan Zhang

The child’s choice continues into the lesson. Build, drawing, description and optional AI makeover lead to an explicitly selected character; a reviewed lesson plan then drives its actions. Stable object identities and a shared timeline keep carrying, sharing and counting consistent during playback, seeking and export. The creative choice is connected to visible mathematical reasoning within Character Studio’s own browser engine.

[Character handoff](../character-studio/TEAM_HANDOFF.md) · [object-conservation and action tests](../character-studio/web_site/tests/story.test.mjs) · [browser verification](verification/browser/final-browser-checks.json).

**Current boundary:** Browser arithmetic is bounded through 10, alongside counting and supported shape tasks. Drawings and AI cartoons move as complete images; arbitrary limbs are not inferred. The team’s other renderers require adapters to use these characters. Engagement and learning benefits remain hypotheses.

### 3. Visual mathematics — Kassymzhan Assimov and Yicong Li

The two approaches make the meaning of a lesson inspectable. The ManimGL-based engine validates mathematical facts and permitted actions before rendering 2D or supported 3D scenes. The themed renderer explicitly represents place-value exchanges, removals and supported answer-feedback modes. The implementation work lies in lesson representations, validation and narration/action timing.

[Manim validation](../math-video-manim/kidsmath/validate.py) · [Manim verification](../math-video-manim/VERIFICATION.md) · [themed storyboard checks](../math-video/math_video/storyboard.py) · [artwork and render evidence](ASSET_FREE_THEMES.md).

**Current boundary:** The engines have separate contracts and supported topic sets. Toby’s coin example and addition/subtraction with two whole-number operands from 0 to 99 support the themed renderer’s answer-checking modes. Arbitrary mathematical prose and automatic transfer from the photo reader remain outside these claims.

### 4. Science explanations — Yicong Li

A catalog indexed by standard codes turns authored questions, observations and explanations into consistent five-scene lessons. Teaching and feedback branches have inspectable scripts and timed storyboards. All 31 topics include a recorded teaching video. This contribution adds concrete demonstrations and reviewable content beyond arithmetic.

[Lesson and feedback construction](../science-video/science_video/lessons.py) · [recorded catalog](../science-video/VIDEO_CATALOG.md) · [archive verification](verification/science-archive-final-review.json).

**Current boundary:** Feedback variants are authored presets. They do not diagnose a child’s reasoning. Standard codes provide an index; they do not certify comprehensive curriculum alignment or pedagogical quality. Scientific accuracy and classroom usefulness need expert review.

## What could become defensible over time

We describe the current work as engineering differentiation. The underlying models and libraries are available to others, and we make no claims of proprietary training data, exclusive intellectual property, network effects or comparative market superiority.

| Contribution | Potential future advantage | Evidence needed to establish it |
| --- | --- | --- |
| Worksheet understanding | A teacher-reviewed set of real-photo failure cases and increasingly reliable clarification policies. | Appropriately consented examples, independent labels and held-out tests of acceptance, repair and retake decisions. |
| Personalized characters | A tested library of character actions and reviewed teaching representations that works across more drawing styles. | Coverage and consistency tests, usable character transfer, and evidence from families that the experience is worth returning to. |
| Visual mathematics | Broader reliable concept coverage supported by a shared conformance suite across rendering approaches. | Teacher-reviewed representations, common object/action expectations and comparison with relevant baselines. |
| Science explanations | A reviewed library of demonstrations and feedback addressing specific misconceptions. | Subject-expert review, classroom observations and documented improvements to explanations. |

These are development hypotheses. Their value would depend on demonstrated reliability and usefulness. Our immediate priority is to connect and evaluate the solution we have built.
