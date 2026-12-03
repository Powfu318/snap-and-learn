# Themed math videos — Yicong Li

Yicong’s renderer creates short themed lessons with animal, background and voice choices. Toby’s coin example and addition or subtraction using two whole numbers from 0 to 99 support three modes: teaching with a blank student answer, confirmation of a correct answer, and correction of an incorrect answer.

## Included behavior

The planner accepts supported text problems, predefined examples and its own storyboard format. Examples cover arithmetic, fractions, coins, number lines, geometry and an authored word problem. This defines the module’s technical coverage; some examples extend beyond K–2, and arbitrary worksheet reading requires a separate component.

## Setup

Use Python 3.10+ and a separate environment from this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-math-video.txt
python -m math_video --help
```

No image pack is required. Four backgrounds and animal poses are drawn locally with Pillow. With FFmpeg/FFprobe and a supported font available:

```sh
python -m math_video --example toby --no-speech
python -m math_video --problem "21 + 35" --no-speech --output output/addition.mp4
python -m math_video --storyboard examples/toby_dimes.json --no-speech
```

These built-in illustrations are new code-drawn fallback art, not recovered originals or AI-generated images. Valid optional PNGs under `assets/math_video/<theme>/` override the corresponding drawings. Supported themes are `dino_space`, `rabbit_forest`, `dog_stadium`, and `fox_ocean`, with `background.png` and the four poses `idle`, `thinking`, `pointing`, and `celebrating`. Explicit ZIP imports retain strict validation; corrupt supplied images are rejected.

Default Edge TTS needs internet. `--voice espeak` needs a separate eSpeak installation. `--no-speech` provides a fully local silent render. [Verified example](../demos/verification/fresh_themed_math.mp4) · [Artwork and unchanged-logic evidence](../docs/ASSET_FREE_THEMES.md) · [Setup index](../docs/SETUP.md).

## Connection to the shared workflow

Toby’s sample matches this module’s exact-count contract. The photo reader uses `visual`; the legacy importer here reads `visuals` or `objects`. Direct transfer can silently lose visual content. An adapter must preserve and validate the objects, equations and intended actions before the components can work together.

Character Studio’s selected artwork also needs an import and animation adapter; the animal themes use a separate pose representation. [Technical contracts](../docs/ARCHITECTURE.md).

## Source preservation

The original nine Python files from `math-video-generation` are organized as the `math_video/` package, with Toby’s JSON at `examples/toby_dimes.json`. The artwork-loading layer supports built-in illustrations; lesson, answer, narration and timing logic remain unchanged. Exact original source versions are preserved in the [audit](../docs/CONTENT_PRESERVATION.json), and the [original README](../docs/source-readmes/math-video-generation.README.md) is retained verbatim.
