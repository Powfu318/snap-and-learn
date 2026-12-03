# Team demonstration guide

[Two-minute written walkthrough](../docs/TWO_MINUTE_WALKTHROUGH.md) for presenting the four parts.

These demonstrations show the components individually. A complete shared workflow remains future work. Download an MP4 if GitHub does not play it inline.

| Contribution / example | Watch or inspect | Origin and scope |
| --- | --- | --- |
| Photo → checked storyboard | [Saved live response](../age-adherence/examples/toby_live_response.json) · [storyboard](../age-adherence/examples/toby_live_storyboard.json) | Saved service outputs. Live deployment and cloud access were outside the final review. |
| Character drawing → AI → selection | [Narrated 42-second demo](../character-studio/demo/Character_Drawing_AI_Demo_42s.mp4) · [silent](../character-studio/demo/Character_Drawing_AI_Demo_42s_Silent.mp4) | Recorded local interface and artwork, with drawing and processing time condensed. Predates the rough-sketch selector. [Details](../character-studio/demo/README.md). |
| Rough-sketch example | [Before/after](../character-studio/demo/latest-rough-sketch/before_after.png) · [portable character](../character-studio/demo/latest-rough-sketch/Square_Hero.character.zip) | Saved original drawing and accepted AI output, with file hashes and recorded timing. Results vary by drawing; review before use. |
| Character acting in a lesson | [Completed example](../character-studio/demo/lesson-with-ai-buddy.mp4) | Character participation within Ryan’s own browser lesson engine. Drawing and cartoon images move intact. |
| Math 2D addition | [Original presentation example](videos/math_2d_3_plus_2.mp4) | 49.433-second 3+2 apple animation preserved from the team's math presentation. The original renderer has not been confirmed. |
| Math 3D addition | [3D balls, 3+2](../math-video-manim/output/add_3_2_3d_voiced.mp4) | Existing Manim output, identical to the video included in the math presentation. |
| Manim verification example | [Narrated 3 + 2 example](verification/fresh_manim_3_plus_2.mp4) · [test/render report](../math-video-manim/VERIFICATION.md) | Verified 24.8-second local render; H.264/AAC, 1080p, 30 fps, Samantha narration. All 207 fast tests passed separately. |
| Make ten | [7+5 lesson](../math-video-manim/kids-math-showtime/output/math_7_plus_5.mp4) | Existing Manim output, identical to the video included in the presentation. |
| Math story | [Mia's apples](../math-video-manim/output/mia_apples_showtime-v2.mp4) | Existing Manim output, identical to the video included in the presentation. |
| Fractions | [Pizza halves/fourths](../math-video-manim/showtime-out/pizza-halves-20261102-183627/final.mp4) | Existing Manim output, identical to the video included in the presentation. |
| Science | [Texture sorting](videos/science_texture_sorting.mp4) | Original 30-second presentation animation. The lesson is selected explicitly and uses the science renderer’s own characters. |
| Themed math verification example | [21 + 35](verification/fresh_themed_math.mp4) · [code and setup](../math-video/README.md) | Verified 30-second silent render with built-in dinosaur/space artwork; no external image files. |
| Complete science video catalog | [31-video archive and topic index](../science-video/VIDEO_CATALOG.md) | Original science contribution: 31 narrated, 30-second teaching videos, each with a script and storyboard. These are saved outputs from the science renderer. |
| Science verification example | [Texture sorting](verification/fresh_science_texture.mp4) · [artwork checks](../docs/ASSET_FREE_THEMES.md) | Verified 30-second silent render with built-in rabbit/forest artwork; no external image files. Eleven artwork regression tests pass across the two renderers. |

The two supplemental videos were previously extracted from the original presentations. Their file hashes match the preservation manifest, and sampled frames show lesson animation without presenter recordings. [Supplemental video provenance](provenance.json).

Four additional videos from the math presentation are identical to existing Manim files and are linked in place. Original outputs, scripts, timing files and posters remain in their component folders.

The public [Character Studio](https://my-lesson-buddy-studio.leftcloak4.chatgpt.site) is Ryan's standalone browser experience. Its full diffusion makeover requires the separately started local service. The planned shared workflow is described in [contracts and next steps](../docs/INTEGRATION_STATUS.md).
