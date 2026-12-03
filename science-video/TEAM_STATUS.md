# Science lessons: setup and verification

Owner: **Yicong Li (`yicongli722`)**. This component turns selected science topics into scripts, animated diagrams and short teaching or feedback videos. Built-in artwork supports rendering without an external image pack; original topic, response, narration and video logic is preserved.

Included: 31 topics, scripts, animated diagrams, feedback options and MP4/storyboard export. [Original presentation demo](../demos/videos/science_texture_sorting.mp4) · [Verified render using built-in artwork](../demos/verification/fresh_science_texture.mp4).

[Complete recorded catalog](VIDEO_CATALOG.md): Yicong’s recorded science contribution includes 31 MP4s with scripts and storyboards in the original downloadable archive. These outputs can be reviewed without installing a renderer.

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

Edge TTS needs internet; eSpeak is a separately installed offline option. The artwork verification example uses silent audio with no API call. [Eleven tests, source hashes and render checks](../docs/ASSET_FREE_THEMES.md).

## Answer input and prepared feedback

The texture helper `build_science_lesson(sample, answer)` checks the authored categories `Rough` and `Smooth`, with blank input selecting teaching. For Sandpaper, `Smooth` selects correction feedback. The catalog and public CLI instead select authored response modes before rendering, using `--response teaching`, `--response correct` or `--response incorrect`. These presets do not diagnose arbitrary reasoning, and the exported MP4 does not listen for a live answer. [Presentation evidence map](../docs/PRESENTATION_ALIGNMENT.md).

## Future connections

Automatic science-topic selection from the reader, Character Studio artwork in this renderer, shared storyboard/action timing and a common team app remain future work. Classroom evaluation should examine scientific accuracy, clarity and how children use these explanations alongside real observations.
