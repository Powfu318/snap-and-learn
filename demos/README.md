# Team demonstration guide

[Two-minute written walkthrough](../docs/TWO_MINUTE_WALKTHROUGH.md) for presenting the four parts.

These are separate development demonstrations. No video below shows the complete team pipeline. Download an MP4 if GitHub does not play it inline.

| Lane / example | Link | Provenance and limit |
| --- | --- | --- |
| Photo → checked storyboard | [Saved live response](../age-adherence/examples/toby_live_response.json) · [storyboard](../age-adherence/examples/toby_live_storyboard.json) | Original service artifacts; deployment and cloud access were not rechecked during consolidation. |
| Character drawing → AI → selection | [Narrated 42-second demo](../character-studio/demo/Character_Drawing_AI_Demo_42s.mp4) · [silent](../character-studio/demo/Character_Drawing_AI_Demo_42s_Silent.mp4) | Actual local UI/artwork, condensed drawing/processing; predates the new rough-sketch selector. [Details](../character-studio/demo/README.md). |
| Latest rough-sketch update | [Before/after](../character-studio/demo/latest-rough-sketch/before_after.png) · [portable character](../character-studio/demo/latest-rough-sketch/Square_Hero.character.zip) | Saved original and actual accepted service output, with hashes and recorded timing. Quality/identity are not guaranteed. |
| Character acting in a lesson | [Completed example](../character-studio/demo/lesson-with-ai-buddy.mp4) | Within Ryan's independent engine; drawing/cartoon artwork moves intact. |
| Math 2D addition | [Original presentation example](videos/math_2d_3_plus_2.mp4) | 49.433-second 3+2 apple animation preserved from the team's math presentation. Renderer provenance beyond the presentation is not inferred. |
| Math 3D addition | [3D balls, 3+2](../math-video-manim/output/add_3_2_3d_voiced.mp4) | Existing Manim output; payload also matches the math presentation example. |
| Fresh Manim verification | [New narrated 3 + 2 example](verification/fresh_manim_3_plus_2.mp4) · [test/render report](../math-video-manim/VERIFICATION.md) | Fresh 24.8-second local render; H.264/AAC, 1080p, 30 fps, Samantha narration. All 207 fast tests passed separately. |
| Make ten | [7+5 lesson](../math-video-manim/kids-math-showtime/output/math_7_plus_5.mp4) | Existing Manim output; payload matches the presentation. |
| Math story | [Mia's apples](../math-video-manim/output/mia_apples_showtime-v2.mp4) | Existing Manim output; payload matches the presentation. |
| Fractions | [Pizza halves/fourths](../math-video-manim/showtime-out/pizza-halves-20261102-183627/final.mp4) | Existing Manim output; payload matches the presentation. |
| Science | [Texture sorting](videos/science_texture_sorting.mp4) | Original 30-second science presentation animation. It does not prove automatic topic inference or Character Studio integration. |
| Fresh themed math verification | [21 + 35](verification/fresh_themed_math.mp4) · [code and setup](../math-video/README.md) | Fresh 30-second silent render with built-in dinosaur/space artwork; no external image files. |
| Complete science video catalog | [31-video archive and topic index](../science-video/VIDEO_CATALOG.md) | Latest original science-branch contribution, with a script and storyboard for every topic. Saved outputs; not new inference or an integrated character pipeline. |
| Fresh science verification | [Texture sorting](verification/fresh_science_texture.mp4) · [artwork checks](../docs/ASSET_FREE_THEMES.md) | Fresh 30-second silent render with built-in rabbit/forest artwork; no external image files. Eleven artwork regression tests pass across the two renderers. |

The two supplemental videos here were copied from already-extracted original lesson payloads, with current hashes matching the earlier source-to-deck preservation manifest. Their sampled frames contain lesson animation, not presenter recordings. [Supplemental video provenance](provenance.json).

Four other math presentation payloads already match videos in the Manim folder exactly; they are linked rather than duplicated. Existing source branch outputs, scripts, timing files and posters remain in their original module folder.

The public [Character Studio](https://my-lesson-buddy-studio.leftcloak4.chatgpt.site) is Ryan's standalone browser experience. Its full diffusion makeover runs locally; the public URL does not connect the team's other backends. [Unfinished connections](../docs/INTEGRATION_STATUS.md).
