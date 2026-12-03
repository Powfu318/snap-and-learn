# Themed math videos — Yicong Li

This module preserves `math-video-generation`. Its nine Python files now form a valid `math_video/` package, and Toby's original JSON is at `examples/toby_dimes.json`. Source bytes are unchanged; the [original README](../docs/source-readmes/math-video-generation.README.md) is retained verbatim.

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

The original four themes were **not uploaded in the source branch**. Supply the original image files, retaining their source/use rights:

```text
assets/math_video/
  dino_space/      background.png idle.png thinking.png pointing.png celebrating.png
  rabbit_forest/  background.png idle.png thinking.png pointing.png celebrating.png
  dog_stadium/    background.png idle.png thinking.png pointing.png celebrating.png
  fox_ocean/      background.png idle.png thinking.png pointing.png celebrating.png
```

With the art, FFmpeg/FFprobe and a supported font available:

```sh
python -m math_video --example toby --no-speech
python -m math_video --problem "42 - 18" --answer 23 --output output/correction.mp4
python -m math_video --storyboard examples/toby_dimes.json --no-speech
```

Default Edge TTS needs internet. `--voice espeak` needs a separate eSpeak installation. Silent mode still needs image assets. [Shared setup index](../docs/SETUP.md).

## Handoff status

Toby's sample matches this module's exact-count contract. Photo-lane scenes use `visual`; the themed legacy importer reads `visuals` or `objects`. An adapter must preserve and validate all visual instructions. Direct handoff is **not integrated**; parsing can silently lose visual content.

Character Studio buddies are not yet imported here. The existing animal themes and their poses are a separate representation. [Remaining architecture work](../docs/ARCHITECTURE.md) · [source preservation](../docs/CONTENT_PRESERVATION.json).
