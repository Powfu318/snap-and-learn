# Core renderer and Showtime evidence

The math presentation shows three visual styles. The repository supports them with a verified core engine and preserved contributor examples. Their inputs, narration and setup requirements differ.

## Core JSON lessons

The `kidsmath` package creates and validates `LessonSpec` JSON, then renders supported 2D or 3D scenes using the team’s fixed action vocabulary. The standard CLI generates template specifications; a natural-language LLM frontend is not implemented in that core path. See [specification construction](kidsmath/spec.py), [validation](kidsmath/validate.py) and the [CLI](kidsmath/cli.py).

Core narration uses macOS `say` with Samantha when available, or silence. The 3D subtitle helper estimates word windows from narration; it is distinct from the saved Kokoro word-timestamp files. [Narration source](kidsmath/narration.py) · [3D subtitle timing](kidsmath/render3d/subtitles.py).

The recorded verification covers **207 passing fast tests** and a separate **24.8-second narrated 1080p render** using Samantha. Two slow pytest render tests were deselected. It does not verify every extension, voice backend or generated Python scene. [Verification report and environment](VERIFICATION.md).

A separate [Kokoro re-voicing helper](kidsmath/render3d/srt_to_voice.py) is included for existing MP4/SRT pairs, using `af_heart` by default. It requires optional Kokoro dependencies and model assets. Its model-size and RAM description is a contributor development note; this review did not run a memory benchmark or fresh re-voicing.

## Preserved Showtime examples

| Example | Source, narration and timing | Saved output |
| --- | --- | --- |
| Make ten: 7 + 5 | [Scene code](kids-math-showtime/scenes.py) · [narration](kids-math-showtime/narration.md) · [voice timeline](kids-math-showtime/voice/timeline.json) · [word timings](kids-math-showtime/voice/vo.words.json) | [Video](kids-math-showtime/output/math_7_plus_5.mp4) · [saved QA](kids-math-showtime/output/math_7_plus_5.qa/qa.json) |
| Mia’s apples | [Scene code](showtime_math/scenes.py) · [narration](showtime_math/narration.md) · [voice timeline](showtime_math/voice/timeline.json) · [word timings](showtime_math/voice/vo.words.json) | [Video](output/mia_apples_showtime-v2.mp4) |
| Pizza sharing | Saved rendered example retained in the contributor’s output folder. | [Video](showtime-out/pizza-halves-20261102-183627/final.mp4) |

The make-ten and Mia’s apples examples retain the scene and Kokoro-related word-timing artifacts that support the presentation’s timing workflow. The pizza entry preserves a rendered video, with narrower provenance. These are examples from the contributor’s Showtime workflow. They are separate from the standard CLI’s Samantha/silent narration path. The repository preserves the authored scene files; it does not establish a packaged, automatic LLM-writing service.

**Runtime dependency:** The two saved scene files import `st_manim`. Its package and installation source are not identified in the captured repository or verified lockfile. The original project points to `kasimjan/kidsapp`; its current tracked tree also does not supply that runtime. Fresh reproduction needs the contributor’s external Showtime setup. The rendered videos remain available to inspect without that setup.

**QA scope:** Saved QA includes warnings, partial phone checks and skipped speech read-back. Read the [saved QA](kids-math-showtime/output/math_7_plus_5.qa/qa.json) and [read-back record](kids-math-showtime/voice/readback.json) as their individual results. They do not establish that every check passed or that every scene was mathematically or pedagogically reviewed.

Template mode uses a closed JSON action set. Showtime scene Python has a separate execution boundary and should not be described as that same template-only path. The presentation’s local-production claim concerns rendering, narration and assembly after scripts, models and assets are ready; any external LLM-writing step has its own connectivity, cost and data-handling requirements.
