# Science module: consolidated setup and status

Owner: **Yicong Li (`yicongli722`)**. The original science source and [README](README.md) are preserved unchanged.

Included: 31 catalog topics (8 kindergarten, 9 Grade 1, 11 Grade 2, 3 shared engineering), scripts, diagrams/animation, feedback options, narration, CLI and MP4/storyboard export. The [original texture-sorting demo](../demos/videos/science_texture_sorting.mp4) is recorded development output, not proof of automatic worksheet interpretation.

## Theme artwork

The original Math Adventure theme images are missing from the source branches. After supplying the 20 images in `../math-video/assets/math_video/`, run from `science-video/`:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m science_video --list
python -m science_video --lesson 2-PS1-1 --script-only
python -m science_video --lesson 2-PS1-1 --asset-dir ../math-video/assets/math_video --voice silent
```

The old implicit sibling path is retained in source; use the explicit `--asset-dir` above for this repository. `--assets-zip /path/to/original/assets.zip` is another supported option. Rendering needs FFmpeg/FFprobe. Edge TTS needs internet; eSpeak is a separately installed offline alternative.

## Not connected yet

- Automatic science-topic selection from the photo reader's output.
- Character Studio artwork/designs inside this renderer.
- A shared reviewed storyboard/action/narration contract.
- A common team app/job and a whole-team end-to-end test.

The authored diagrams illustrate investigations. Real observations and hands-on classroom tests remain appropriate, as the original guide explains.
