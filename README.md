# Snap & Learn: Reimagining How Young Children Learn with Personalized, Age-Adaptive AI Tutoring

UChicago MS in Applied Data Science capstone. Snap & Learn turns what a child is learning into a short explanation pitched at that child's age, with a summary for the parent. The first use case: a parent takes a photo of a K-2 textbook page and the child gets an age-appropriate explainer video. Target market: US, English first.

## Lanes

| Folder | What it does | Owner |
|---|---|---|
| `age-adherence/` | Photo → kid-level explainer storyboard → scoring of age fit and accuracy against regular LLM calls | Shengbo Qian |
| _(add your lane)_ | e.g. video generation (Manim), parent summary, app | |

Each lane keeps its own README, code and results in its folder.

## Current results (age-adherence)

- Recommended setup: Claude Sonnet 5.5 + structured prompt. It passes the K-2 readability rule on every page, has a factual mistake on 2 of 28 EngageNY pages, and costs about $0.02 per explanation.
- Scoring: readability rule (5 formulas + sentence lengths), blind AI judge (Claude Opus 5.5, 3 runs), rule-based math check, human spot check.
- Simulated phone photos keep the age fit but raise mistakes from 1 to 4 (typical photo) and 9 (poor photo) of 28 pages.

Details and how to run: [`age-adherence/README.md`](age-adherence/README.md).

## Keys

Never commit API keys. Set them as environment variables (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`). `.env` files are ignored.

## Data license

Test pages in `age-adherence/pages/engageny/` and `age-adherence/sources/engageny/` are from EngageNY / Eureka Math, CC BY-NC-SA 3.0.
