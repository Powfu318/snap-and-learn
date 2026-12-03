# Snap & Learn: Reimagining How Young Children Learn with Personalized, Age-Adaptive AI Tutoring

UChicago MS in Applied Data Science capstone. Snap & Learn turns what a child is learning into a short explanation pitched at that child's age, with a summary for the parent. The first use case: a parent takes a photo of a K-2 textbook page and the child gets an age-appropriate explainer video. Target market: US, English first.

## Lanes

| Folder | What it does | Owner |
|---|---|---|
| `age-adherence/` | Photo → kid-level explainer storyboard → scoring of age fit and accuracy against regular LLM calls | Shengbo Qian |
| [`character-studio/`](character-studio/README.md) | Personalized character builder/drawing, local AI description and cartoon makeover, demos, and lesson-video integration | Ryan Zhang (`zryan0201`) |
| _(add your lane)_ | e.g. video generation (Manim), parent summary, app | |

Each lane keeps its own README, code and results in its folder.

## How the age-adherence lane works

```
photo ──► 1. photo check ──► 2. write explanation ──► 3. checks ──► 4. video storyboard ──► video lane
          (sharpness;          (Gemini 4 Argon,         (K-2 reading   (exact counts, equations,
           retake if very       structured prompt,       rule + math    actions; validator checks
           blurry)              child's age)             check; 1 fix)  every number is on screen)
```

Live as one service on Cloud Run in the school project (`snap-learn-explain`, sign-in required).
Format of the hand-off: [`age-adherence/STORYBOARD_FORMAT.md`](age-adherence/STORYBOARD_FORMAT.md);
a storyboard made live from a phone photo: [`age-adherence/examples/toby_live_storyboard.json`](age-adherence/examples/toby_live_storyboard.json).

## Current results (age-adherence)

- **Model choice:** a stronger model cut mistakes far more than a longer prompt (Haiku 17/28 pages with a mistake vs Sonnet 2/28, judged by Claude Opus).
  On the school GCP project, Gemini 4 Argon has a mistake on 3/28 pages vs 5/28 for Claude Sonnet 5.5 (blind, Gemini judge). Default: Gemini 4 Argon.
- **Real phone photos:** 30 photos (10 pages x normal, casual, poor): 1 page with a mistake per shooting style, 0 false sums. Results: `age-adherence/results_v2/real_photos/`.
- **Age-adaptive:** the same page for ages 5, 7, 9 grows from 49 to 82 to 119 words on average, with correct math. Results: `age-adherence/results_v2/age_adaptive/`.
- **Scoring:** K-2 readability rule, rule-based math check, blind AI judge (3 runs, majority), human check of the judge.

## Where things are (age-adherence/)

| Path | What |
|---|---|
| `src/service.py` | The web service: `POST /explain` and a demo page at `/` |
| `src/prompts.py` | All prompts: structured writer, age rules, storyboard, judge |
| `src/photo_quality.py` | Photo sharpness check (retake / warning) |
| `src/metrics.py`, `src/math_check.py` | Reading-level rule and math check |
| `src/storyboard.py` | Validator for the video storyboard |
| `src/pipeline.py`, `src/real_photos.py`, `src/age_adaptive.py` | Experiments: generate, judge, real photos, ages |
| `pages/` | Test pages: 28 EngageNY K-2 pages and 30 real phone photos |
| `results_v2/` | Experiment results (each folder has a `summary.md`) |
| `notebooks/run_on_school_gcp.ipynb` | Runs the experiments in Colab on the school project |
| `Dockerfile` | Container for Cloud Run |

Details and how to run: [`age-adherence/README.md`](age-adherence/README.md).

## Keys

Never commit API keys. On the school project, Gemini runs on Vertex AI with your Google sign-in (no key).
Other providers read `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` from the environment. `.env` files are ignored.

## Data license

Test pages in `age-adherence/pages/engageny/` and `age-adherence/sources/engageny/` are from EngageNY / Eureka Math, CC BY-NC-SA 3.0.
