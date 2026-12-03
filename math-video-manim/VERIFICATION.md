# Fresh Manim verification

Verified locally on **2026-12-02** with macOS Apple Silicon and Python 3.12.13:

- **207 fast tests passed**, with the two slow render tests deselected.
- One separate, fresh **3 + 2 narrated 2D render** completed: **24.8 seconds**, 1920 × 1080, 30 fps, H.264 video and AAC audio.
- The file decodes successfully. Subtitles contain the spoken count and final equation; sampled frames show three red and two yellow objects, numbered through five.

[Watch the fresh example](../demos/verification/fresh_manim_3_plus_2.mp4) · [Subtitles](../demos/verification/fresh_manim_3_plus_2.srt) · [Sampled frames](../docs/verification/manim/contact-sheet.jpg) · [Machine-readable report](../docs/CURRENT_MANIM_CHECKS.json) · [Passing JUnit output](../docs/verification/manim/fast-tests.xml)

## Reproduce the verified Mac environment

From this directory, with `uv`, FFmpeg/FFprobe and the macOS graphics/text libraries available:

```sh
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements-verified-macos-py312.lock.txt
PYTEST_ADDOPTS='--junitxml=fast-tests.xml' .venv/bin/python -m pytest -q
.venv/bin/python -m kidsmath render --topic addition --grade 0 --numbers 3 2 --voice Samantha --out output/fresh_addition.mp4
```

The lockfile records the environment actually used. It includes macOS-specific packages and is not a claim of Linux/Windows compatibility. Other machines still need their graphics, text and FFmpeg prerequisites. The original `requirements.txt` remains unchanged.

## Compatibility findings

ManimGL 1.7.2 imports legacy `pkg_resources`. The fresh environment required `setuptools<81`; the tested lock records the resolved version. ManimGL also parses process arguments during import, so pytest-only report options belong in `PYTEST_ADDOPTS` rather than the process CLI. Both initial failures and the successful rerun are retained in the verification folder.

The example uses the local Mac Samantha voice with no paid API. Its original rendering, mathematics, narration and test code were not changed. This verifies one renderer example; it does not verify a shared photo/character pipeline, every lesson, or child learning outcomes.
