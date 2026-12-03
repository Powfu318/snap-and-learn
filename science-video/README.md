# Science Adventure for K–2

Generate English science mini lessons for kindergarten through second grade. The catalog covers 8 kindergarten, 9 Grade 1, 11 Grade 2, and 3 shared engineering lessons. The original texture sorting lesson is included once as `2-PS1-1`, with its four samples and moving sort cards. Other topics use animated diagram cards, a short question, and evidence-based feedback.

The topics introduce parts of the [Illinois K–2 science standards](https://www.isbe.net/Documents/K-Grade-2.pdf). The lesson diagrams illustrate investigations. Use real observations and hands-on tests in class.

## Run

Run the commands from the `science-video/` directory. Use Python 3.10 or later. Install FFmpeg with FFprobe for video output. Colab users can install system dependencies with `!apt-get -qq install -y ffmpeg espeak fonts-dejavu-core` and run these commands with a leading `!` after changing into this directory.

```bash
python -m pip install -r requirements.txt
python -m science_video --list
python -m science_video --lesson 2-PS1-1 --script-only
python -m science_video --lesson 2-PS1-1 --assets-zip /path/to/assets.zip --voice silent
python -m science_video --grade 1 --assets-zip /path/to/assets.zip
```

Use the original `assets.zip` from Math Adventure. The asset loader accepts the full ZIP or four split ZIPs using repeated `--assets-zip` flags. You can also use `--asset-dir` and point it at the directory containing the four theme folders. When the math and science folders are siblings in Snap and Learn, the science module looks for the existing assets in `../snap-and-learn-math-video/assets/math_video`. This keeps one copy of the images in the repository.

Leave the background unset to use the lesson's suggested theme, or pass `--background dino_space` to use the space background and matching dinosaur. Use `--character` to override the animal, `--response incorrect` for a sample correction, and `--texture-focus 'Glass marble'` to change the sample in the texture lesson. See `python -m science_video --help` for the complete list.

Use `--all` for all 31 topics. Batch output is grouped by lesson code and a run ID. Each successful video produces a 30-second MP4, narration TXT, and timed storyboard JSON. The batch manifest records individual failures. The default online narration uses Edge TTS. For offline narration, install eSpeak and pass `--voice espeak`. Choose `--voice silent` for a render check.

## Python modules

| Module | Responsibility |
| --- | --- |
| `lessons.py` | Topic catalog, scripts, scene data, and response modes |
| `assets.py` | Load and validate the original four asset themes |
| `renderer.py` | Background and character composition, sample sorting, and diagram animation |
| `audio.py` | Narration generation and scene timing |
| `video.py` | MP4 encoding and script/storyboard export |
| `__main__.py` | Command line interface for a single topic, a grade, or the full catalog |

For GitHub's browser upload, extract the delivered ZIP and drag the `science-video` directory into the repository upload page on your selected branch.
