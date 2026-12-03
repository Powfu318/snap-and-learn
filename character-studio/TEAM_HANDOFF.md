# Character Studio: team handoff

Owner: **Ryan Zhang (`zryan0201`)**. Submission branch: **`codex/character-studio`**. Run commands from this `character-studio/` directory, not the team repository root.

## Why this layer exists

The child creates the actor that performs an explanation. The product hypothesis is that a personally chosen buddy can make practice feel more inviting and easier to follow. This is an implemented interaction design, not an established learning benefit. The original drawing and the child's final choice remain central.

## Current architecture

```text
Build parts ───────────────┐
Describe → Qwen → parts ───┤
Draw/import ───────────────┼→ child selection → saved character/package
  ├→ Swin detail polish ──┤                          │
  └→ local diffusion ─────┘                          ▼
                                  reviewed question + source props
                                                    │
                                  frozen action/narration timeline
                                                    │
                                        playback / video export
```

Qwen text-to-parts, Swin detail restoration, and DreamShaper/ControlNet cartoon generation solve different tasks. Qwen selects existing editable parts; Swin restores details; diffusion produces new raster artwork guided by the drawing. The public site runs the first two browser features. Diffusion runs only in the separately started local Python service.

## Character exchange contract

The shared exchange is a `.character.zip` containing `character.json`, `character.png`, and optional `README.txt`.

- `character.png`: **600 × 800 RGBA**, transparent exterior and retained white interior details.
- Manifest `version`: **1**; `name`: bounded display name; `source`: `builder` or `drawing`; `sha256`: hash of the exact PNG bytes.
- `design`: the supported parts design for builder characters; null/absent for drawing-only artwork. Other metadata such as ID and creation date are implementation-specific.
- Browser import verifies the ZIP structure, bounded sizes, PNG dimensions, manifest, and PNG hash before creating a new record. Pixels remain the appearance source of truth; editing compatible parts creates a new version.
- Use [the accepted Square Hero package](demo/latest-rough-sketch/Square_Hero.character.zip) or [the modular Orbit Helper example](examples/characters/orbit_helper.character.zip) to exercise import.

Reference implementations: `web_site/dist/modules/library.js`, `character_studio/assets.py`, and `character_studio/images.py`.

## Connecting the other teammate components

1. **Photo/storyboard lane:** receive a supported, adult-reviewed question and its original picture/object cutouts. The browser planner uses a bounded internal lesson specification; it does not currently consume Shengbo's storyboard service response directly. Add an explicit validating adapter rather than assuming the schemas match.
2. **Character snapshot:** bind the approved image and compatible parts to the reviewed lesson. Retain source hashes and the selected version. Later edits to a draft/library must not silently replace the prepared lesson's character.
3. **Rendering:** modular characters expose authored joints and hand anchors. Drawing/cartoon characters are rendered as intact artwork with a prop anchor; arbitrary arms/hands are not inferred. A Manim/science renderer can consume the same approved PNG, but needs an adapter for its action vocabulary and coordinate system.
4. **Animation/narration:** use one checked timeline, preserve object identities/counts, and reveal counts after completed mathematical actions. Existing browser playback, seeking, and export share this timeline.

The Manim and science video branches remain independent. No cloud inference integration or automatic matching between all team schemas is asserted by this submission.

## Latest rough-sketch mechanism

`lesson_video/cartoon_makeover.py` retains the original RGB image for img2img and derives Canny guidance. Auto mode chooses develop for sparse linework or uncolored line art; the user can override it. Sparse develop mode fills closed contours and thickens open strokes into a bounded silhouette proxy before edge detection. This is geometric preprocessing, not a semantic body-part detector.

DreamShaper 8 + ControlNet generate a proposal with preset style, denoising strength, contour weight, and guidance duration. Palette anchors ignore the default dark pen and pale antialias pixels. Checks cover source coverage, placement, size, foreground alignment, clipping, connectedness, and visible/shape change. Pale paper connected to the frame edges is removed while enclosed white details stay.

The pretrained safety checker remains enabled and fails closed when approval is missing. Its screen is not comprehensive child-content moderation; geometry checks do not verify anatomy, accessories, or the child's meaning. The latest very thin stick test can still produce a bar-like arm and an awkward body, so comparison and adult review remain necessary. [Exact parameters and model pins](docs/LOCAL_CARTOON.md).

## Runtime and data boundaries

| Component | Execution / setup |
| --- | --- |
| Describe it | Qwen3-0.6B in a dedicated browser WebGPU worker; about 580 MB first-use download. |
| Refine details | Swin2SR in browser, about 8 MB plus runtime; WebGPU or slower CPU fallback. |
| Cartoon makeover | Local Python, DreamShaper 8 and ControlNet; about 3.5 GB model setup. |
| Narration | Checked-in browser clips; optional local Kokoro regeneration. |
| Storage | Browser drafts/collection or local Python library; explicit portable export. |

The local service binds to loopback, checks Host/Origin and a custom mutation header, binds jobs to a source SHA-256, uses per-job bearer tokens, limits concurrency, and supports cancellation. The public website does not probe or send drawing pixels to localhost. No paid API key is needed for the normal workflows. Optional legacy Gemini/API adapters remain disabled unless deliberately configured.

No model weights, credentials, local libraries, private presentations, presenter recordings, or teammate recordings are included. Download model files under their own licenses during explicit setup.
