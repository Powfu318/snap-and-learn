# Science module: setup and current verification

Owner: **Yicong Li (`yicongli722`)**. The original topic, response, narration and video logic is preserved. New built-in artwork removes the external image-pack requirement; optional original PNG/ZIP loading is retained.

Included: 31 topics, scripts, animated diagrams, feedback options and MP4/storyboard export. [Original presentation demo](../demos/videos/science_texture_sorting.mp4) · [Fresh asset-free render](../demos/verification/fresh_science_texture.mp4).

[Complete recorded catalog](VIDEO_CATALOG.md): Yicong’s latest branch update includes 31 MP4s with scripts and storyboards in the original downloadable archive. These outputs can be reviewed without installing a renderer.

## Run without an image pack

From `science-video/`, with Python 3.10+, Pillow and FFmpeg/FFprobe:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m science_video --list
python -m science_video --lesson 2-PS1-1 --script-only
python -m science_video --lesson 2-PS1-1 --voice silent
```

Four built-in themes supply locally drawn backgrounds and four animal poses. Default rendering falls back to them wherever an optional PNG is absent. Explicit `--asset-dir` and `--assets-zip` inputs retain strict complete-pack validation. The default optional art location is now the sibling `math-video/assets/math_video/`, resolved from the module rather than the working directory.

Edge TTS needs internet; eSpeak is a separately installed offline option. The fresh verification uses silent audio with no API call. [Eleven tests, source hashes and fresh render checks](../docs/ASSET_FREE_THEMES.md).

## Future connections

Automatic science-topic selection from the reader, Character Studio artwork in this renderer, shared storyboard/action timing and a common team app remain future work. The new artwork does not create those connections or certify scientific content accuracy. Real observations and classroom tests remain appropriate.
