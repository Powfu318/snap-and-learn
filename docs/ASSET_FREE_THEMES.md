# Theme artwork without a separate image pack

The original 20 background/animal PNGs were not recovered. Following the team's decision to remove that requirement, themed math and science now draw their default artwork locally with Pillow. These are new deterministic illustrations, not recovered images or AI-generated artwork.

## What changed

- Four themes are available: `dino_space`, `rabbit_forest`, `dog_stadium`, and `fox_ocean`.
- Each theme has a background and four mascot poses: idle, thinking, pointing, and celebrating.
- Missing default images use built-in artwork. Valid supplied PNGs override the corresponding illustration; corrupt supplied PNGs fail explicitly.
- Explicit ZIP imports still require a complete, valid pack. Validation happens before persistent copying, so a rejected pack leaves no partial override. ZIP path and size checks remain in place.
- Science's optional default image directory is resolved relative to the source package. An explicitly supplied `--asset-dir` remains strict.

Only the artwork-loading layer changed. Seven lesson, storyboard, narration, and video-encoding files have identical before/after hashes. Regression fixtures also retain the same teaching, correct-answer, correction, and subtraction plans. The original versions of adapted source files are retained in the [preservation archive](CONTENT_PRESERVATION.md).

## Verified examples

| Example | Result | Evidence |
| --- | --- | --- |
| Themed math: 21 + 35 | Fresh 30-second render using the dinosaur/space theme | [MP4](../demos/verification/fresh_themed_math.mp4) · [storyboard](../demos/verification/fresh_themed_math.storyboard.json) · [sampled frames](verification/theme_art/math-frames.png) |
| Science: texture sorting, 2-PS1-1 | Fresh 30-second render using the rabbit/forest theme | [MP4](../demos/verification/fresh_science_texture.mp4) · [storyboard](../demos/verification/fresh_science_texture.storyboard.json) · [script](../demos/verification/fresh_science_texture.script.txt) · [sampled frames](verification/theme_art/science-frames.png) |

Both examples used **zero external theme files**. Each is H.264, 960 × 540, 18 fps / 540 frames, with a silent AAC track. Both passed a full FFmpeg decode, and frames were inspected at 1, 8, 15, 22, and 28 seconds. No paid API or online narration was used.

All **11 artwork regression tests passed**, covering all theme/pose combinations, deterministic transparent mascots, both renderers' background/character choices, valid PNG overrides, rejected corrupt/incomplete packs, ZIP bounds, and unchanged lesson fixtures. [Machine-readable report and hashes](verification/theme_art/asset-free-verification.json).

## Reproduce

Install each module's requirements and FFmpeg/FFprobe as described in [setup](SETUP.md). From the repository root, using the corresponding environment:

```sh
python scripts/test_builtin_theme_art.py
PYTHONPATH=math-video python -m math_video --problem "21+35" --theme dino_space --no-speech --output demos/verification/fresh_themed_math.mp4
PYTHONPATH=science-video python -m science_video --lesson 2-PS1-1 --voice silent --background rabbit_forest --character rabbit_forest --output output/science_texture_check
```

The science command writes its MP4 and sidecars into the chosen output directory. The checked science sample was copied from that output into the demo folder. Online voices and optional custom packs have separate installation/access requirements.

This change makes the standalone renderers reproducible without the old art pack. Connecting the photo reader and personalized Character Studio artwork to these team renderers remains future work; the artwork fallback does not add those adapters.
