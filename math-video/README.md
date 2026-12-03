# Themed math videos — Yicong Li

This module preserves `math-video-generation`. Its nine Python files now form a valid `math_video/` package, and Toby's original JSON is at `examples/toby_dimes.json`. Original source is preserved in the audit; the asset-loading layer now supports built-in artwork while lesson, answer, narration and timing logic remain unchanged. The [original README](../docs/source-readmes/math-video-generation.README.md) is retained verbatim.

## Included behavior

The planner supports teaching, verification and correction for supported problems/answers, predefined examples and its own storyboard contract. Examples cover arithmetic, fractions, coins, number lines, geometry and an authored word problem. This is not arbitrary worksheet understanding or evidence that every example fits K–2.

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

Default Edge TTS needs internet. `--voice espeak` needs a separate eSpeak installation. `--no-speech` provides a fully local silent render. [Fresh example](../demos/verification/fresh_themed_math.mp4) · [Artwork and unchanged-logic evidence](../docs/ASSET_FREE_THEMES.md) · [Setup index](../docs/SETUP.md).

## Handoff status

Toby's sample matches this module's exact-count contract. Photo-lane scenes use `visual`; the themed legacy importer reads `visuals` or `objects`. An adapter must preserve and validate all visual instructions. Direct handoff is **not integrated**; parsing can silently lose visual content.

Character Studio buddies are not yet imported here. The existing animal themes and their poses are a separate representation. [Remaining architecture work](../docs/ARCHITECTURE.md) · [source preservation](../docs/CONTENT_PRESERVATION.json).
