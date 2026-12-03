# Character Studio — Ryan Zhang

**A child creates the character that helps explain the lesson.** Build a buddy from editable parts, draw one, describe an idea to a local language model, or ask local AI to develop a rough drawing into a cartoon proposal. The chosen buddy carries, shares, counts, and explores in a checked lesson video.

This is Ryan's self-contained contribution to **Snap & Learn**, packaged on `codex/character-studio`. It includes the latest working source, including the rough-sketch changes that were not yet committed to the separate development repository. Other teammates' files remain at the team repository root; all of this contribution lives here.

[Try the public browser studio](https://my-lesson-buddy-studio.leftcloak4.chatgpt.site) · [Watch the demo](demo/Character_Drawing_AI_Demo_42s.mp4) · [Latest rough-sketch result](demo/latest-rough-sketch/before_after.png) · [Technical handoff](TEAM_HANDOFF.md) · [Full project overview](PROJECT_OVERVIEW.md)

## See the feature

![An actual saved rough sketch alongside its local AI cartoon proposal.](demo/latest-rough-sketch/before_after.png)

This comparison uses the saved development drawing and the actual local-service output. The description requested a friendly red-and-blue superhero with a square head and smile. No real-child identity, general drawing success rate, or learning benefit is asserted. The original and the chosen PNG are included, along with a portable character package and service evidence.

| Demo | What it shows |
| --- | --- |
| [42-second narrated workflow](demo/Character_Drawing_AI_Demo_42s.mp4) | Drawing, local AI makeover, comparison, explicit selection, and saving into the lesson flow. |
| [42-second silent version](demo/Character_Drawing_AI_Demo_42s_Silent.mp4) | The same presentation demo without audio. |
| [Lesson with an AI buddy](demo/lesson-with-ai-buddy.mp4) | An earlier generated lesson showing whole-artwork character participation. |
| [Latest result and portable character](demo/latest-rough-sketch/) | The later rough-sketch update, original, accepted result, `.character.zip`, and evidence. |

The recorded workflow predates the latest sketch-routing selector. Drawing and processing time are condensed. See [demo provenance and limits](demo/README.md), the [transcript](demo/workflow-transcript.txt), and the [read-along script](demo/presentation-read-along.txt). GitHub may require downloading an MP4 to play it.

## What is implemented

| Creation route | Implementation | Child control |
| --- | --- | --- |
| Build it | Validated body/face/accessory parts and colors; authored joints and hand anchors. | Edit individual parts, save copies, preview movement. |
| Draw it | Brush, eraser, shapes, fill, mirror, import, undo/redo. | Original artwork is retained. |
| Describe it | Browser-local Qwen3-0.6B proposes a constrained parts/color design. | Accept the proposal and edit its existing parts. It does not invent new image assets. |
| Refine details | Browser-local Swin2SR restoration with bounded changes. | Compare, adjust strength, and explicitly select. A clean stick figure can look nearly unchanged. |
| Cartoon makeover | Local DreamShaper 8 img2img + ControlNet Canny. Automatic, preserve, and develop modes; style/change controls; palette and image checks. | Compare original/proposal and choose. Output is raster artwork, not an editable parts rig. |
| Use in lessons | Frozen reviewed lesson, original worksheet cutouts or story objects, timed narration, Canvas/MediaRecorder or Python/FFmpeg export. | Adult review before playback; export/import portable characters. |

The latest rough-sketch update adds automatic sparse/line-art routing, a bounded solid-form guide for thin strokes, relaxed-but-bounded development geometry checks, rejection of near-copies, exclusion of default dark pen ink from palette anchors, and improved pale-paper removal. [Exact mechanism, settings, and limits](docs/LOCAL_CARTOON.md).

## Run the current combined studio

Clone this branch and open the nested folder in VS Code:

```sh
git clone --branch codex/character-studio --single-branch https://github.com/Powfu318/snap-and-learn.git
cd snap-and-learn/character-studio
```

Build the browser dependencies first. They are reproducible from the pinned lockfile and are not committed:

```sh
cd web_site
npm ci
npm run build
npm test
cd ..
```

For the full local cartoon makeover, install `uv`, then explicitly set up the local Python environment and model files:

```sh
uv venv .venv-cartoon --python 3.12
uv pip install --python .venv-cartoon/bin/python -r requirements-cartoon.lock.txt
.venv-cartoon/bin/python -m lesson_video.cartoon_setup --download
.venv-cartoon/bin/python -m lesson_video.cartoon_web --port 8613
```

Open **http://127.0.0.1:8613/**. Choose **Draw it**, describe the important features, choose **Build a fuller cartoon from my sketch** and **Balanced**, then generate and compare. Save the selected buddy and continue into a lesson. The first setup downloads about 3.5 GB; ordinary inference uses local cached weights and has no API fees. Apple silicon is the verified development path; other devices can be slower or need adjustment.

On macOS, the included **Setup / Start / Stop Local Cartoon Studio.command** files provide model setup and background launch/stop after the browser build. The Mac must remain awake. `127.0.0.1` works only on the computer running the service.

For browser-only preview without diffusion:

```sh
python3 -m http.server 8610 --bind 127.0.0.1 --directory web_site/dist
```

Open **http://127.0.0.1:8610/**. The public website and static preview support the browser features and portable character imports; the larger diffusion redraw requires the local service above. Browser Describe and polish require explicit model downloads and a compatible device.

The older standalone Python character editor is also included: [its setup and guide](character_studio/README.md). It is a separate implementation from the combined browser studio.

## Technical reading and team integration

- [Team handoff](TEAM_HANDOFF.md): character package, animation boundary, source integrity, and integration points.
- [Local diffusion pipeline](docs/LOCAL_CARTOON.md): pinned models, guidance, safety/geometric checks, and actual inference limits.
- [Text-to-parts AI](web_site/BUDDY_AI_NOTES.md) and [detail restoration](web_site/DRAWING_POLISH_NOTES.md).
- [Browser workflow](web_site/README.md), [architecture](docs/ARCHITECTURE.md), [setup](docs/SETUP.md), [visual tour](docs/SHOWCASE.md), and [complete documentation index](docs/README.md).
- [Evaluation and caveats](docs/EVALUATION.md); the supporting worksheet research corpus and reports are preserved as an appendix, separate from character quality claims.
- [Publication scope](PUBLICATION.md), [third-party notices](THIRD_PARTY_NOTICES.md), and [snapshot provenance](SOURCE_MANIFEST.json).

Shengbo's cloud reader/storyboard service and the separate team math/science renderers are not connected automatically by this branch. Their existing files and branches remain intact. The handoff document identifies how this character layer can connect to them.

## What works today

The included browser lesson engine supports addition with totals through 10, nonnegative subtraction through 10, counting through 10, and circles, triangles, squares, and rectangles. Broader teammate lesson engines have their own ranges. Automatic worksheet reading is experimental and requires adult correction/review when it fails.

Safety/geometric checks are prototype safeguards. They do not guarantee semantic fidelity, correct anatomy, or comprehensive child-content screening. Very sparse sketches can become awkward shapes even after passing geometric checks. Parts characters have authored joints; drawing and cartoon characters move as whole artwork. No automatic limb rig or measured learning-outcome claim is made.

## Validation

Run offline cartoon/service checks from this directory after installing the cartoon environment:

```sh
.venv-cartoon/bin/python -m unittest tests.test_cartoon_makeover -q
```

The browser suite is `npm test` inside `web_site/`. The full Python suite uses the larger lesson environment described in [setup](docs/SETUP.md); optional dependency/model checks may skip when unavailable. See [the submission verification record](SUBMISSION_CHECK.json) for the checks actually run on this packaged snapshot.

The pinned Node dependency tree currently reports one high-severity transitive `tar` advisory through `onnxruntime-node`. It is recorded in the verification report; the browser build uses the Transformers web distribution. Dependency refresh remains a follow-up, and this prototype is not certified production-ready.
