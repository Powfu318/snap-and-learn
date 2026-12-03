# Presentation evidence map

This guide supports the **16-slide Drive edition of Snap & Learn_Capstone_Presentation** reviewed on December 2, 2026. The presentation was inspected read-only and left unchanged. The local 15-slide PowerPoint is an earlier edition; this map follows the current Drive slide order, including the updated character pipeline on slide 8 and the closing slide 16.

The deck has five agenda sections because it begins with the problem. GitHub organizes the implementation into four contributions: worksheet understanding, personalized characters, visual mathematics and science explanations.

## Slide-by-slide support

| Slides | Presentation subject | Repository support | How to interpret the evidence |
| --- | --- | --- | --- |
| 1–2 | Project, team and roadmap | [Project overview](../README.md) and its four contribution sections. | The problem section introduces the four implementation areas. |
| 3 | Motivation, population figures and learning research | [Presentation source notes](PRESENTATION_SOURCES.md) · [project rationale](PROJECT_RATIONALE.md). | National population and assessment figures provide context. Published study effects are not measured effects of Snap & Learn. |
| 4 | Photo intake, clarification and recorded evaluation | [Guardian policy](../age-adherence/src/guardian.py) · [original study summary](../age-adherence/results_v2/guardian/summary.md) · [case-row audit](verification/presentation-reader-evidence.json). | Clean-page, clarification and refusal counts can be recounted. The 87-input aggregate is the contributor’s recorded summary, with five cases retained only as a CSV comment. |
| 5 | Grade inference and storyboard output | [Math-grade case rows](../age-adherence/results_v2/guardian/items.csv) · [ELA case rows](../age-adherence/results_v2/guardian_ela/items.csv) · [storyboard contract](../age-adherence/STORYBOARD_FORMAT.md). | Retained records support 28/28 clean math grade matches and 15/18 English grade matches. Consumers must inspect validation findings before accepting a storyboard. |
| 6 | Build, draw, describe and improve a buddy | [Character Studio guide](../character-studio/README.md) · [description workflow](../character-studio/web_site/BUDDY_AI_NOTES.md) · [drawing restoration](../character-studio/web_site/DRAWING_POLISH_NOTES.md). | Description proposes editable existing parts. Detail restoration and generative cartoon makeover are separate workflows. |
| 7 | Character-creation video | [42-second silent example](../character-studio/demo/Character_Drawing_AI_Demo_42s_Silent.mp4) · [demo provenance and timing](../character-studio/demo/README.md). | The saved demonstration condenses drawing and processing time. It precedes the newer rough-sketch selector, whose evidence is included separately. |
| 8 | Sketch-guided local cartoon generation | [Local cartoon pipeline](../character-studio/docs/LOCAL_CARTOON.md) · [implementation](../character-studio/lesson_video/cartoon_makeover.py) · [latest accepted result](../character-studio/demo/latest-rough-sketch/). | RGB input, Canny/ControlNet guidance, DreamShaper 8, palette processing and screening are implemented. The child reviews and selects; checks do not guarantee identity or anatomy. |
| 9 | 2D, 3D and Showtime examples | [Manim guide](../math-video-manim/README.md) · [demo guide](../demos/README.md) · [Showtime evidence](../math-video-manim/SHOWTIME_EVIDENCE.md). | Core JSON lessons and preserved Showtime examples are different execution paths. |
| 10–11 | Structured/code authoring, Kokoro and word timing | [Showtime scripts and timing files](../math-video-manim/SHOWTIME_EVIDENCE.md) · [core lesson specification](../math-video-manim/kidsmath/spec.py). | The saved Showtime examples support the illustrated timing workflow. Its external runtime is not packaged; the core CLI does not provide an automatic natural-language LLM writer. |
| 12 | Local production, API and 207 tests | [Verified core renderer](../math-video-manim/VERIFICATION.md) · [API source](../math-video-manim/kidsmath/api.py). | The 207 passing fast tests and separate narrated render cover the core engine. That render used Samantha. Kokoro belongs to the saved Showtime/re-voicing examples; media production and any LLM-writing step have separate requirements. |
| 13 | Science workflow and settings | [Science setup](../science-video/TEAM_STATUS.md) · [catalog source](../science-video/science_video/lessons.py) · [shared workflow contracts](INTEGRATION_STATUS.md). | Selected lesson, theme, character and voice inputs are implemented. Automatic transfer from the reader into science-topic selection remains future work. |
| 14 | Teaching, confirmation and correction | [Texture answer helper and catalog presets](../science-video/science_video/lessons.py) · [CLI](../science-video/science_video/__main__.py). | The texture helper checks blank/Rough/Smooth answers. Catalog and CLI modes use authored response presets selected before rendering. The saved video does not listen for an answer during playback. |
| 15 | Sandpaper correction and 31 completed videos | [Original texture example](../demos/videos/science_texture_sorting.mp4) · [complete catalog](../science-video/VIDEO_CATALOG.md) · [31-video verification](verification/science-archive-final-review.json). | The presentation’s original correction demonstration uses Samantha. The 31-topic archive contains eSpeak teaching recordings; the later built-in-artwork verification is a separate silent example. |
| 16 | Closing | The four credited contributors match the [project overview](../README.md). | The shared product journey is the next development phase. |

## Recorded reader results and denominators

The presentation’s reader results originate in the contributor’s saved development reports. They are model-judged results, with three blind judge calls and majority voting, using the same recorded model family as the reader/writer. They are not independent human adjudication or a learning-outcome study.

- **0/27** counts clean-page explanations; the guardian asked for clarification on the remaining page. The baseline **3/28** counts all baseline explanations. The denominators differ for that reason.
- **10/10** covered cases asked a question, and **3/3** non-school cases were refused. Covered and cut cases were simulated.
- **28/28** clean math grade matches count every input, including the clarification case. English grade matching is **15/18**, with all three misses off by one grade.
- The study summary records **87 inputs and one minor mistake**. The retained CSV has **82 complete case records**, plus a comment reporting five more explanation/no-mistake cases. Their full original traces were not retained in the repository. The aggregate must remain attributed to the recorded summary.
- The saved timing is approximately **15 seconds to return a question**, and a **29-second median explanation**. These are development observations, not response-time guarantees.

[Guardian summary](../age-adherence/results_v2/guardian/summary.md) · [baseline report](../age-adherence/results_v2/gemini_vs_claude/summary.md) · [ELA report](../age-adherence/results_v2/guardian_ela/summary.md) · [independent retained-row recount](verification/presentation-reader-evidence.json).

## The shared workflow and current demonstrations

The photo-to-video sequence on slides 3 and 13 expresses the intended team experience. Each component has implementation and demonstration evidence. A complete reader → selected Character Studio buddy → team math/science renderer journey still requires shared adapters and verification. Character participation already works within Studio’s own browser engine.

In the character integration notes, **600 × 800** is the canonical character artwork/anchor coordinate frame. It is mapped into a **1280 × 720** lesson canvas. Whole-image characters use attachment anchors; the system does not infer arbitrary articulated limbs.

The repository supports the presentation through original source, recorded research, saved demonstrations and clearly scoped verification. It does not establish universal interpretation accuracy, guaranteed AI fidelity, a complete shared deployment, or demonstrated gains in children’s learning.
