# Snap and Learn Math Videos

Generate 30-second math lesson videos from a question, an example, or a storyboard JSON. Each MP4 has a companion storyboard with the spoken lines, objects, equations, actions, and actual scene timing.

## Run locally or in Colab

Use Python 3.10 or newer and install FFmpeg with FFprobe. In Colab, clone the repository, change into its directory, and install the same dependencies. The four supplied themes are included in `assets/math_video/`.

```bash
python -m pip install -r requirements-math-video.txt
python -m math_video --example toby --no-speech
python -m math_video --problem "42 - 18" --answer 23 --output output/correction.mp4
python -m math_video --example fraction_calculation --output output/fractions.mp4
```

The default voice uses Edge TTS and needs internet access. Use `--no-speech` for a silent preview, or install eSpeak and pass `--voice espeak` for offline narration. Use `python -m math_video --help` for example names, themes, and other options.

### Lesson behavior

For addition and subtraction with operands from 0 to 99, the planner shows carrying, borrowing, or negative results as appropriate. Omit the answer for teaching, submit a wrong answer for correction, or submit the correct answer for verification. Other numeric expressions use exact rational arithmetic and a shorter explanation.

The example library also covers multiplication, division, fractions, coins, number lines, geometry, and a word problem with a supplied solution. Bring your own verified answer and explanation when authoring a new word problem. Toby’s Dimes asks for the value in cents. Two dimes plus three dimes equals 50 cents.

### Video team handoff

Supply a storyboard with `--storyboard path/to/storyboard.json`. See `examples/toby_dimes.json` for the exact-count schema. Each scene includes `narration`, `objects`, `equation`, and `actions`. The renderer also accepts the original lesson schema with `title`, `narration`, and object groups such as fractions and shapes. In that schema, visual objects appear progressively. For exact-count scenes, use the supported preset actions shown in the example.

## Modules

| File | Responsibility |
| --- | --- |
| `math_video/assets.py` | Theme config and asset loading |
| `math_video/storyboard.py` | Arithmetic, storyboard validation, and exact-count lesson plans |
| `math_video/lessons.py` | Multiplication, division, fractions, coins, shape, and word-problem builders |
| `math_video/drawing.py` | Drawing helpers for the original lesson visuals |
| `math_video/renderer.py` | Shared themed frame renderer |
| `math_video/audio.py` | Narration and scene timing |
| `math_video/video.py` | Shared MP4 encoder and storyboard export |
| `math_video/__main__.py` | Command-line entry point |
