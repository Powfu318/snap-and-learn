# Set up and review individual modules

The repository contains independent runtimes. There is no universal installer or root application launcher. Start with [the repository overview](../README.md), [integration status](INTEGRATION_STATUS.md), and [recorded demonstrations](../demos/README.md). Check [SUBMISSION_CHECKS.md](SUBMISSION_CHECKS.md) for commands actually verified during consolidation; the commands below are module setup instructions.

Each section starts from the repository root. Use a separate Python environment for each module; installing every requirements file into one environment is not a supported setup. Model weights, credentials, and the themed math/science artwork are not included.

## Age-adherence — Shengbo Qian

Read [`age-adherence/README.md`](../age-adherence/README.md) for experiments and [`STORYBOARD_FORMAT.md`](../age-adherence/STORYBOARD_FORMAT.md) for the handoff contract. Saved results and examples can be inspected without contacting a model.

For the local service, the [Dockerfile](../age-adherence/Dockerfile) is the fuller dependency reference: `requirements.txt` alone omits the web and photo-check dependencies.

```sh
cd age-adherence
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt "anthropic[vertex]" google-auth requests "setuptools<81" fastapi uvicorn python-multipart opencv-python-headless
uvicorn service:app --app-dir src --port 8080
```

The default provider expects school-project Google credentials, project configuration, and model access. Set those using the existing service's documented environment settings before requesting generation. Optional Anthropic/OpenAI-compatible providers need their own configuration. The repository's recorded provider/model names are source settings; availability was not freshly verified here.

The service also supports replay through `LLM_PROVIDER=replay` and `REPLAY_FILE` pointing to a suitable saved model-output text file. Replay is an offline stand-in, not new inference. Inspect `src/service.py` before choosing a fixture. No newly verified cloud deployment or cloud call is implied by these instructions.

## Character Studio — Ryan Zhang

The [module README](../character-studio/README.md) covers the combined browser studio, the local diffusion service, and the older standalone Python editor. Browser build dependencies are reproducible from its lockfile.

```sh
cd character-studio/web_site
npm ci
npm run build
npm test
python3 -m http.server 8610 --bind 127.0.0.1 --directory dist
```

Open `http://127.0.0.1:8610/`. Describe and detail-polish features require explicit browser model downloads and a compatible device. The static browser preview does not run the local diffusion makeover.

For local DreamShaper/ControlNet generation, start from the repository root and follow the separate setup:

```sh
cd character-studio
uv venv .venv-cartoon --python 3.12
uv pip install --python .venv-cartoon/bin/python -r requirements-cartoon.lock.txt
.venv-cartoon/bin/python -m lesson_video.cartoon_setup --download
.venv-cartoon/bin/python -m lesson_video.cartoon_web --port 8613
```

This requires `uv`, the browser build above, and about 3.5 GB of explicitly downloaded model files. Open `http://127.0.0.1:8613/` on the computer running the service. Apple silicon is the recorded development path. Read [local cartoon setup and limitations](../character-studio/docs/LOCAL_CARTOON.md) and [the team handoff](../character-studio/TEAM_HANDOFF.md).

## ManimGL math — Kassym

Use [`math-video-manim/README.md`](../math-video-manim/README.md). This module pins ManimGL 1.7.2 (`manimlib`), which differs from Manim Community. Rendering needs its graphics/text dependencies and FFmpeg; narration uses macOS `say` when available, or the silent backend. The source README distinguishes the TeX requirements of its sample scene from the plain-text lesson scenes.

```sh
cd math-video-manim
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m kidsmath spec --topic addition --grade 0 --numbers 3 2 > lesson.json
python -m kidsmath validate lesson.json
python -m kidsmath render-spec lesson.json --silent --out output/review_addition.mp4
```

The last command requires the rendering runtime; successful JSON validation alone does not verify rendering. See the module guide for `--style 3d`, topic restrictions, its API, and existing sample videos. The setup above does not connect it to the other modules.

## Themed math — Yicong

See [`math-video/README.md`](../math-video/README.md). Its source package is `math-video/math_video/`; run commands from `math-video/`.

```sh
cd math-video
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-math-video.txt
python -m math_video --help
```

Video rendering additionally needs FFmpeg/FFprobe and all 20 missing theme PNGs. Supply the original artwork under `math-video/assets/math_video/`: four folders named `dino_space`, `rabbit_forest`, `dog_stadium`, and `fox_ocean`, each with `background.png`, `idle.png`, `thinking.png`, `pointing.png`, and `celebrating.png`. The original asset ZIP is not included either.

Only after supplying those assets, a native-plan render command is:

```sh
python -m math_video --storyboard examples/toby_dimes.json --no-speech --output output/toby_dimes.mp4
```

`--no-speech` avoids online narration; it still requires artwork and the video tools. Shengbo's `visual` storyboard is not a supported visual handoff to the legacy importer. See [the exact mismatch](INTEGRATION_STATUS.md#confirmed-storyboard-mismatch).

## Science — Yicong

Use [`science-video/README.md`](../science-video/README.md) together with [`TEAM_STATUS.md`](../science-video/TEAM_STATUS.md), which clarifies the collected layout and missing assets. Python 3.10 or later is required by the module guide.

```sh
cd science-video
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m science_video --list
python -m science_video --lesson 2-PS1-1 --script-only
```

Listing the 31 topics and exporting draft JSON/narration text do not require the theme artwork or FFmpeg. For full video, supply the same 20 PNGs described above and install FFmpeg/FFprobe. Then use the explicit sibling path:

```sh
python -m science_video --lesson 2-PS1-1 --asset-dir ../math-video/assets/math_video --voice silent
```

The preserved source's implicit default is `../snap-and-learn-math-video/assets/math_video`, which does not match this repository's `math-video/` folder. Passing `--asset-dir` corrects the path; the files must still be supplied. Alternatively, use `--assets-zip /path/to/original-assets.zip` with an actual asset archive.

Default science narration uses online Edge TTS. `--voice silent` avoids that request; `--voice espeak` requires a locally installed eSpeak. See the module guide for batch selection, quality, response modes, and output manifests.

## Verification boundaries

Keep module checks separate from integration acceptance. Installing dependencies, listing topics, validating JSON, replaying stored outputs, or watching included MP4s does not prove that the complete team pipeline runs. Current consolidation checks and remaining limitations belong in [SUBMISSION_CHECKS.md](SUBMISSION_CHECKS.md); original branch documentation remains under [`source-readmes/`](source-readmes/).
